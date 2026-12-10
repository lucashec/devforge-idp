# Phase 6 — Observability

## Goal

Provide a GitOps-managed observability stack for the local K3d platform so
platform metrics, application OTLP telemetry, logs, and traces can be queried
and alerted on from Grafana.

## Architecture and ownership

- Argo CD owns all observability releases and configuration after bootstrap.
- `kube-prometheus-stack` provides Prometheus, Grafana, Alertmanager, Kubernetes
  metrics exporters, default dashboards, and baseline alert rules.
- Loki stores logs and Tempo stores traces using local persistent volumes.
- OpenTelemetry Collector is the in-cluster OTLP gateway. It sends metrics to
  Prometheus remote-write, logs to Loki's OTLP endpoint, and traces to Tempo.
- Grafana, Prometheus, Alertmanager, Loki, and Tempo remain ClusterIP services.
  Grafana is accessed with a local port-forward; no public ingress is created.
- Retention is seven days. PVCs use the cluster's default StorageClass.
- The Grafana administrator password is provided by an out-of-band Kubernetes
  Secret; credentials and data are never committed to Git.

## Application integration

Applications must instrument their runtime with an OpenTelemetry SDK or agent
and export OTLP to the Collector service. The platform does not automatically
instrument application code or collect container stdout/stderr. Collector
receivers are internal cluster services and are not exposed through Traefik.

## Alerting and dashboards

The Prometheus Operator chart installs its default dashboards and alert rules.
Forge adds a platform overview dashboard and alerts for Collector export
failures. Alert rules are evaluated by Prometheus and visible in Alertmanager.
Notification delivery is not configured until an authenticated receiver and
its credentials are provisioned.

## Acceptance criteria

- Argo CD reconciles all chart releases and observability configuration from
  pinned chart versions.
- PVCs bind using the cluster's default StorageClass, and configured retention
  is seven days.
- Grafana is reachable only through a local port-forward and uses an
  externally provisioned administrator Secret.
- Grafana has Prometheus, Loki, and Tempo data sources, the platform overview
  dashboard, and chart-provided Kubernetes dashboards.
- An instrumented application can export metrics, logs, and traces over OTLP;
  the data is queryable from Grafana.
- Collector export failure alert rules are loaded and evaluated by Prometheus.
- The stack remains internal-only and no credentials are stored in Git.

Phase 6 remains In Progress until the stack is reconciled on K3d and the
telemetry, persistence, dashboard, and alert acceptance criteria are verified
at runtime.
