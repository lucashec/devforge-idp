# Phase 6 — Observability

## Stack

Argo CD installs pinned Helm releases for:

- `kube-prometheus-stack`: Prometheus, Grafana, Alertmanager, Kubernetes
  exporters, default dashboards, and baseline alert rules.
- Loki: single-binary log storage with seven-day retention.
- Tempo: local trace storage with seven-day retention.
- OpenTelemetry Collector: OTLP gateway for application metrics, logs, and
  traces.

The stack is scoped to the `observability` namespace. Services are internal;
the setup does not create public DNS records or ingress routes.
The kube-prometheus-stack control-plane Services for CoreDNS, etcd, the
controller manager, scheduler, and kube-proxy are disabled because the chart
places them in `kube-system`, outside the observability project's allowed
destination. Metrics from those components are therefore not collected.

## Grafana administrator Secret

Grafana reads the `forge-grafana-admin` Secret in the `observability`
namespace. Provision it as an encrypted SealedSecret by following the
[Phase 7 runbook](phase-7.md). Never commit its plaintext values.

## Access Grafana

After Argo CD reports the observability Applications as Synced and Healthy:

```bash
kubectl -n observability port-forward svc/forge-prometheus-grafana 3000:80
```

Open `http://localhost:3000` and authenticate with the credentials sealed into
`forge-grafana-admin`. Prometheus, Alertmanager, Loki, and Tempo have no public
endpoints.

## Send application telemetry

Instrument applications with an OpenTelemetry SDK or agent and configure OTLP
HTTP export to the in-cluster Collector:

```text
OTEL_SERVICE_NAME=<application-name>
OTEL_EXPORTER_OTLP_ENDPOINT=http://forge-otel-opentelemetry-collector.observability.svc.cluster.local:4318
OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
```

The Collector forwards metrics to Prometheus, logs to Loki, and traces to
Tempo. This configures the destination only; applications remain responsible
for producing telemetry. Container stdout/stderr collection and automatic
instrumentation are not part of this phase.

## Alerts and retention

Prometheus Operator's built-in alert rules and dashboards are enabled. Forge
also provisions a platform overview dashboard and alerts when the Collector
reports failed exports. Alerts are evaluated and visible in Prometheus and
Alertmanager; notification integrations are not enabled until an authenticated
receiver is provisioned.

Prometheus, Loki, and Tempo retain data for seven days. Their PVCs use the
Kubernetes default StorageClass. Monitor available local disk capacity.

## Validation

Run the repository checks:

```bash
python scripts/validate_phase6.py
```

PowerShell:

```powershell
python scripts/validate_phase6.py
```

Static validation does not replace a live K3d acceptance run. Phase 6 remains
In Progress until the Applications become Healthy, PVCs bind, telemetry can be
queried, and the Collector alerts are loaded.
