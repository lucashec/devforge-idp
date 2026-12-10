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

## Provision the Grafana administrator Secret

Create the namespace and secret out of band before Argo CD reconciles the
Grafana release. The secret must contain `admin-user` and `admin-password`
keys. Do not commit the secret or its values to Git.

Bash (Linux/macOS/WSL):

```bash
kubectl create namespace observability --dry-run=client -o yaml | kubectl apply -f -
read -r -s -p "Grafana admin password: " GRAFANA_PASSWORD
printf '\n'
kubectl -n observability create secret generic grafana-admin \
  --from-literal=admin-user=admin \
  --from-literal=admin-password="$GRAFANA_PASSWORD" \
  --dry-run=client -o yaml | kubectl apply -f -
unset GRAFANA_PASSWORD
```

PowerShell:

```powershell
kubectl create namespace observability --dry-run=client -o yaml | kubectl apply -f -
$grafanaPassword = Read-Host "Grafana admin password" -AsSecureString
$plainPassword = [System.Net.NetworkCredential]::new("", $grafanaPassword).Password
kubectl -n observability create secret generic grafana-admin `
  --from-literal=admin-user=admin `
  --from-literal=admin-password=$plainPassword `
  --dry-run=client -o yaml | kubectl apply -f -
Remove-Variable plainPassword, grafanaPassword
```

The secret is a temporary out-of-band bootstrap dependency until Phase 7
provides managed secret delivery.

## Access Grafana

After Argo CD reports the observability Applications as Synced and Healthy:

```bash
kubectl -n observability port-forward svc/forge-prometheus-grafana 3000:80
```

Open `http://localhost:3000` and authenticate with the credentials used for
the `grafana-admin` Secret. Prometheus, Alertmanager, Loki, and Tempo have no
public endpoints.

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
