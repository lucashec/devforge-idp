# Forge GitOps Repository

This directory is the platform GitOps source of truth consumed by Argo CD.
The repository is deliberately structured before app onboarding automation is
introduced in Phase 5.

## Layout

- `projects/` — Argo CD AppProjects and their source/destination policies.
- `applications/` — declarative application resources registered in Phase 5.
- `environments/` — environment-specific configuration overlays.

Argo CD itself is installed by the Phase 4 Helm bootstrap. AppProject
`forge-apps` restricts application sources to this repository, destination to
the in-cluster `forge-apps` namespace, and allowed resource kinds to the
application workload types.

Do not commit Kubernetes Secrets or credentials. Application state should be
proposed through reviewed Git changes and reconciled by Argo CD after merge.

