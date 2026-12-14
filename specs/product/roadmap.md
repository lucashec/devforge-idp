# Forge IDP — Technical Roadmap

## Phase 0 — Repository Foundation

**Status:** Completed

### Deliverables

- Repository structure.
- Project constitution.
- Product vision.
- Initial GitHub validation workflow.
- Repository configuration.

## Phase 1 — Specification and Architecture

**Status:** Completed

### Deliverables

- Functional requirements.
- Non-functional requirements.
- Developer journeys.
- Architecture overview.
- Network topology.
- Security model.
- Deployment model.
- Architecture Decision Records (ADRs).
- Application contract design.

## Phase 2 — Infrastructure Foundation

**Status:** Completed

### Deliverables

- Docker environment.
- Terraform modules.
- Ansible roles and playbooks.
- Network configuration.
- Technitium DNS.
- Cloudflare integration.
- Cloudflare Tunnel.

## Phase 3 — Kubernetes Platform

**Status:** Completed

### Deliverables

- K3d cluster.
- Traefik.
- Kubernetes namespaces.
- Role-Based Access Control (RBAC).
- Storage.
- Platform bootstrap.

## Phase 4 — CI/CD and GitOps

**Status:** Completed

### Deliverables

- GitHub Actions.
- GitHub Container Registry (GHCR) integration.
- ArgoCD.
- Helm.
- GitOps repository structure.

## Phase 5 — Automated Application Onboarding

**Status:** In Progress

### Deliverables

- `app.yaml` contract.
- JSON Schema validation.
- Application templates.
- GitOps registration automation.
- Automated deployment.
- DNS and ingress provisioning.

## Phase 6 — Observability

**Status:** In Progress

### Deliverables

- OpenTelemetry.
- Prometheus.
- Grafana.
- Loki.
- Tempo.
- Alertmanager.
- Dashboards and alerts.

## Phase 7 — Security and Governance

**Status:** In Progress

### Deliverables

- Secrets management.
- Trivy.
- Kyverno.
- RBAC hardening.
- Supply chain security.
- Policy enforcement.

## Phase 8 — End-to-End Validation

**Status:** In Progress

### Deliverables

- Automated integration tests.
- Application onboarding tests.
- DNS and TLS validation.
- GitOps reconciliation tests.
- Observability validation.
- Backup and recovery tests.
- Operational documentation.