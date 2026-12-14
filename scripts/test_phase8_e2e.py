import argparse
from contextlib import contextmanager
import json
import re
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid


KUBECTL_CONTEXT = "k3d-forge"
TELEMETRY_SERVICE = "forge-phase8-e2e"
APPLICATION_NAME_PATTERN = re.compile(r"^[a-z0-9]([-a-z0-9]*[a-z0-9])?$")
HOSTNAME_PATTERN = re.compile(
    r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+$"
)
GITOPS_APPLICATIONS = (
    "forge-gitops",
    "forge-observability-prometheus",
    "forge-observability-loki",
    "forge-observability-tempo",
    "forge-observability-collector",
    "forge-observability-config",
    "forge-security-sealed-secrets",
    "forge-security-kyverno",
    "forge-security-policies",
)


class CheckFailure(RuntimeError):
    pass


def require(condition, message):
    if not condition:
        raise CheckFailure(message)


def kubectl_json(*arguments):
    command = [
        "kubectl",
        "--context",
        KUBECTL_CONTEXT,
        "--request-timeout=20s",
        *arguments,
        "-o",
        "json",
    ]
    result = subprocess.run(
        command, check=False, capture_output=True, text=True, timeout=30
    )
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise CheckFailure(f"{' '.join(command)} failed: {detail}")
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise CheckFailure(f"kubectl returned invalid JSON: {error}") from error


def verify_context():
    result = subprocess.run(
        ["kubectl", "config", "current-context"],
        check=False,
        capture_output=True,
        text=True,
        timeout=15,
    )
    require(result.returncode == 0, f"kubectl context lookup failed: {result.stderr.strip()}")
    actual = result.stdout.strip()
    require(
        actual == KUBECTL_CONTEXT,
        f"refusing live checks on context '{actual}'; expected '{KUBECTL_CONTEXT}'",
    )


def verify_nodes():
    nodes = kubectl_json("get", "nodes")["items"]
    require(len(nodes) == 3, f"expected three K3d nodes, found {len(nodes)}")
    not_ready = []
    for node in nodes:
        conditions = {
            condition["type"]: condition["status"]
            for condition in node["status"].get("conditions", [])
        }
        if conditions.get("Ready") != "True":
            not_ready.append(node["metadata"]["name"])
    require(not_ready == [], f"Kubernetes nodes are not Ready: {', '.join(not_ready)}")


def verify_observability_storage():
    claims = kubectl_json(
        "get", "persistentvolumeclaims", "--namespace", "observability"
    )["items"]
    require(claims, "observability namespace has no persistent volume claims")
    unbound = [
        claim["metadata"]["name"]
        for claim in claims
        if claim.get("status", {}).get("phase") != "Bound"
    ]
    require(unbound == [], f"observability PVCs are not Bound: {', '.join(unbound)}")


def verify_grafana():
    with port_forward("forge-prometheus-grafana", 80) as grafana:
        health = _http_json(f"{grafana}/api/health")
    require(
        health.get("database") == "ok",
        "Grafana health endpoint did not report a healthy database",
    )


def verify_application(name):
    application = kubectl_json(
        "get", "application.argoproj.io", name, "--namespace", "argocd"
    )
    sync_status = application.get("status", {}).get("sync", {}).get("status")
    health_status = application.get("status", {}).get("health", {}).get("status")
    require(
        sync_status == "Synced" and health_status == "Healthy",
        f"Argo CD Application {name} is {sync_status}/{health_status}, expected Synced/Healthy",
    )


def verify_workload(application_name, hostname):
    namespace = f"forge-app-{application_name}"
    deployment = kubectl_json(
        "get", "deployment", application_name, "--namespace", namespace
    )
    expected_replicas = deployment.get("spec", {}).get("replicas", 1)
    available_replicas = deployment.get("status", {}).get("availableReplicas", 0)
    require(
        available_replicas >= expected_replicas,
        f"Deployment {namespace}/{application_name} has "
        f"{available_replicas}/{expected_replicas} available replicas",
    )
    kubectl_json("get", "service", application_name, "--namespace", namespace)
    ingress = kubectl_json("get", "ingress", application_name, "--namespace", namespace)
    hosts = {
        rule.get("host")
        for rule in ingress.get("spec", {}).get("rules", [])
        if rule.get("host")
    }
    require(hostname in hosts, f"Ingress {namespace}/{application_name} does not route {hostname}")


def verify_dns_and_tls(hostname, port, expected_address):
    try:
        addresses = {
            result[4][0]
            for result in socket.getaddrinfo(hostname, port, type=socket.SOCK_STREAM)
        }
    except socket.gaierror as error:
        raise CheckFailure(f"DNS resolution failed for {hostname}: {error}") from error
    require(addresses, f"DNS returned no addresses for {hostname}")
    if expected_address:
        require(
            expected_address in addresses,
            f"{hostname} resolved to {sorted(addresses)}, expected {expected_address}",
        )

    context = ssl.create_default_context()
    try:
        with socket.create_connection((hostname, port), timeout=10) as raw_socket:
            with context.wrap_socket(raw_socket, server_hostname=hostname) as tls_socket:
                certificate = tls_socket.getpeercert()
                require(certificate, f"TLS endpoint for {hostname} did not present a certificate")
    except (OSError, ssl.SSLError) as error:
        raise CheckFailure(f"TLS validation failed for {hostname}:{port}: {error}") from error
    return {
        "addresses": sorted(addresses),
        "certificate_expires": certificate.get("notAfter", "unknown"),
    }


def _free_local_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


@contextmanager
def port_forward(service, remote_port, namespace="observability", timeout=20):
    local_port = _free_local_port()
    output = tempfile.TemporaryFile(mode="w+t", encoding="utf-8")
    process = subprocess.Popen(
        [
            "kubectl",
            "--context",
            KUBECTL_CONTEXT,
            "--namespace",
            namespace,
            "port-forward",
            "--address",
            "127.0.0.1",
            f"service/{service}",
            f"{local_port}:{remote_port}",
        ],
        stdout=output,
        stderr=subprocess.STDOUT,
        text=True,
    )
    deadline = time.monotonic() + timeout
    try:
        while time.monotonic() < deadline:
            if process.poll() is not None:
                output.seek(0)
                raise CheckFailure(
                    f"kubectl port-forward for {service} exited: {output.read().strip()}"
                )
            try:
                with socket.create_connection(("127.0.0.1", local_port), timeout=0.25):
                    break
            except OSError:
                time.sleep(0.2)
        else:
            raise CheckFailure(f"timed out opening port-forward for {service}")
        yield f"http://127.0.0.1:{local_port}"
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        output.close()


def _http_json(url, payload=None, timeout=10):
    data = None
    headers = {"Accept": "application/json"}
    if payload is not None:
        data = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read()
    except (urllib.error.URLError, TimeoutError) as error:
        raise CheckFailure(f"HTTP request to {url} failed: {error}") from error
    if not body:
        return {}
    try:
        return json.loads(body)
    except json.JSONDecodeError as error:
        raise CheckFailure(f"HTTP endpoint {url} returned invalid JSON") from error


def build_otlp_payloads(run_id, timestamp_ns=None):
    timestamp = str(timestamp_ns or time.time_ns())
    trace_id = uuid.uuid4().hex
    span_id = uuid.uuid4().hex[:16]
    metric_name = f"forge_phase8_e2e_signal_{run_id}"
    log_message = f"forge-phase8-e2e-{run_id}"
    resource = {
        "attributes": [
            {"key": "service.name", "value": {"stringValue": TELEMETRY_SERVICE}},
            {"key": "forge.phase8.run_id", "value": {"stringValue": run_id}},
        ]
    }
    metrics = {
        "resourceMetrics": [
            {
                "resource": resource,
                "scopeMetrics": [
                    {
                        "scope": {"name": "forge.phase8.e2e"},
                        "metrics": [
                            {
                                "name": metric_name,
                                "unit": "1",
                                "gauge": {
                                    "dataPoints": [
                                        {
                                            "timeUnixNano": timestamp,
                                            "asInt": "1",
                                        }
                                    ]
                                },
                            }
                        ],
                    }
                ],
            }
        ]
    }
    logs = {
        "resourceLogs": [
            {
                "resource": resource,
                "scopeLogs": [
                    {
                        "scope": {"name": "forge.phase8.e2e"},
                        "logRecords": [
                            {
                                "timeUnixNano": timestamp,
                                "observedTimeUnixNano": timestamp,
                                "severityNumber": 9,
                                "severityText": "INFO",
                                "body": {"stringValue": log_message},
                            }
                        ],
                    }
                ],
            }
        ]
    }
    traces = {
        "resourceSpans": [
            {
                "resource": resource,
                "scopeSpans": [
                    {
                        "scope": {"name": "forge.phase8.e2e"},
                        "spans": [
                            {
                                "traceId": trace_id,
                                "spanId": span_id,
                                "name": "forge-phase8-e2e",
                                "kind": 1,
                                "startTimeUnixNano": timestamp,
                                "endTimeUnixNano": str(int(timestamp) + 1_000_000),
                            }
                        ],
                    }
                ],
            }
        ]
    }
    return metrics, logs, traces, trace_id, log_message, metric_name


def _poll(check, description, timeout=90):
    deadline = time.monotonic() + timeout
    last_error = None
    while time.monotonic() < deadline:
        try:
            return check()
        except CheckFailure as error:
            last_error = error
            time.sleep(2)
    raise CheckFailure(f"{description} did not become available: {last_error}")


def verify_telemetry():
    run_id = uuid.uuid4().hex
    metrics, logs, traces, trace_id, log_message, metric_name = build_otlp_payloads(run_id)
    with port_forward("forge-otel-opentelemetry-collector", 4318) as collector:
        for signal, payload in (
            ("metrics", metrics),
            ("logs", logs),
            ("traces", traces),
        ):
            _http_json(f"{collector}/v1/{signal}", payload)

    with port_forward("prometheus-operated", 9090) as prometheus:
        def metric_ingested():
            response = _http_json(
                f"{prometheus}/api/v1/query?query="
                f"{urllib.parse.quote(metric_name)}"
            )
            require(response.get("status") == "success", "Prometheus query failed")
            require(response.get("data", {}).get("result"), "synthetic metric not found")

        _poll(metric_ingested, "Prometheus synthetic metric ingestion")

        def alerts_loaded():
            response = _http_json(f"{prometheus}/api/v1/rules?type=alert")
            names = {
                rule["name"]
                for group in response.get("data", {}).get("groups", [])
                for rule in group.get("rules", [])
            }
            expected = {
                "ForgeCollectorSpanExportFailures",
                "ForgeCollectorLogExportFailures",
                "ForgeCollectorMetricExportFailures",
            }
            require(expected.issubset(names), "Forge Collector alert rules are not loaded")

        alerts_loaded()

    kubectl_json(
        "get", "configmap", "forge-platform-overview", "--namespace", "observability"
    )

    with port_forward("loki-gateway", 80) as loki:
        query = f'{{service_name="{TELEMETRY_SERVICE}"}} |= "{log_message}"'
        parameters = urllib.parse.urlencode(
            {
                "query": query,
                "start": str(time.time_ns() - 300_000_000_000),
                "end": str(time.time_ns()),
                "limit": "10",
                "direction": "backward",
            }
        )

        def log_ingested():
            response = _http_json(f"{loki}/loki/api/v1/query_range?{parameters}")
            require(response.get("status") == "success", "Loki query failed")
            require(response.get("data", {}).get("result"), "synthetic log not found")

        _poll(log_ingested, "Loki synthetic log ingestion")

    with port_forward("tempo", 3200) as tempo:
        def trace_ingested():
            response = _http_json(f"{tempo}/api/traces/{trace_id}")
            require(
                response.get("batches"),
                "synthetic trace was not found in Tempo",
            )

        _poll(trace_ingested, "Tempo synthetic trace ingestion")


def parse_arguments():
    parser = argparse.ArgumentParser(
        description=(
            "Run read-only K3d/application checks and send uniquely tagged "
            "synthetic telemetry through the observability stack."
        )
    )
    parser.add_argument("--application", required=True, help="already-onboarded application name")
    parser.add_argument("--hostname", required=True, help="application ingress hostname")
    parser.add_argument("--tls-port", type=int, default=443)
    parser.add_argument(
        "--expected-address",
        help="optional IP address that DNS must include (omit for proxied/tunnel DNS)",
    )
    parser.add_argument(
        "--skip-telemetry",
        action="store_true",
        help="skip synthetic telemetry export and backend query checks",
    )
    arguments = parser.parse_args()
    require(
        APPLICATION_NAME_PATTERN.fullmatch(arguments.application) is not None,
        "--application must be a lowercase DNS-compatible name",
    )
    require(
        len(arguments.application) <= 53,
        "--application must be at most 53 characters",
    )
    require(
        HOSTNAME_PATTERN.fullmatch(arguments.hostname) is not None
        and len(arguments.hostname) <= 253
        and all(len(label) <= 63 for label in arguments.hostname.split(".")),
        "--hostname must be a lowercase DNS hostname",
    )
    require(
        1 <= arguments.tls_port <= 65535,
        "--tls-port must be between 1 and 65535",
    )
    return arguments


def main():
    arguments = parse_arguments()
    if shutil.which("kubectl") is None:
        raise CheckFailure("kubectl is required and must be available on PATH")
    checks = [
        ("K3d context and nodes", lambda: (verify_context(), verify_nodes())),
        ("Observability persistent volumes", verify_observability_storage),
        ("Grafana health", verify_grafana),
        ("Argo CD reconciliation", lambda: [verify_application(name) for name in (
            *GITOPS_APPLICATIONS,
            arguments.application,
        )]),
        (
            "Onboarded workload",
            lambda: verify_workload(arguments.application, arguments.hostname),
        ),
        (
            "DNS and TLS",
            lambda: verify_dns_and_tls(
                arguments.hostname,
                arguments.tls_port,
                arguments.expected_address,
            ),
        ),
    ]
    if not arguments.skip_telemetry:
        checks.append(("Metrics, logs, traces, and alert rules", verify_telemetry))

    failures = []
    for name, check in checks:
        try:
            result = check()
            if name == "DNS and TLS":
                print(
                    f"PASS {name}: addresses={', '.join(result['addresses'])}; "
                    f"certificate_expires={result['certificate_expires']}"
                )
            else:
                print(f"PASS {name}")
        except (CheckFailure, OSError, subprocess.SubprocessError) as error:
            failures.append((name, str(error)))
            print(f"FAIL {name}: {error}", file=sys.stderr)

    if failures:
        print(
            f"Phase 8 live checks failed ({len(failures)} of {len(checks)}).",
            file=sys.stderr,
        )
        return 1
    print(f"Phase 8 live checks passed ({len(checks)} checks).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
