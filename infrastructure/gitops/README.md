# Forge GitOps Repository

This directory is the platform GitOps source of truth consumed by Argo CD.
Application onboarding automation adds reviewed Application and workload
resources to the established structure.

## Layout

- `registry/projects/` — Argo CD AppProjects and their source/destination policies.
- `registry/applications/` — Argo CD Application resources registered by onboarding.
- `workloads/` — generated namespace-scoped Kubernetes resources per application.
- `dns/` — DNS hostname and exposure desired-state records for provider automation.
- `environments/` — environment-specific configuration overlays.

Argo CD itself is installed by the Phase 4 Helm bootstrap. AppProject
`forge-apps` restricts application sources to this repository and destinations
to generated `forge-app-*` namespaces. The root Application watches
`registry/`; generated Application resources reconcile only their
name-specific workload path.

Do not commit Kubernetes Secrets or credentials. Application state should be
proposed through reviewed Git changes and reconciled by Argo CD after merge.

The `forge-observability` project and its child Applications manage the Phase 6
metrics, logs, traces, and dashboard stack in the dedicated `observability`
namespace. See [the Phase 6 runbook](../../docs/phase-6.md) for credential
bootstrap, local access, and application OTLP configuration.

