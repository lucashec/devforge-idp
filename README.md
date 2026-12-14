# Forge IDP

**Forge Internal Developer Platform**

An Internal Developer Platform focused on automation, infrastructure management, GitOps, application onboarding, security, and observability.

## Vision

Build a reproducible and automated platform where developers can deploy applications through declarative configuration and GitHub workflows, without manually managing infrastructure or Kubernetes resources.

## Main Capabilities

- Infrastructure provisioning with Terraform.
- Configuration management with Ansible.
- Docker-based local infrastructure.
- Local Kubernetes environment with K3d.
- Private DNS and networking.
- Traefik reverse proxy and ingress.
- GitHub Actions CI/CD.
- GitHub Container Registry (GHCR).
- ArgoCD GitOps.
- Automated application onboarding.
- Helm-based application deployment.
- OpenTelemetry observability.
- Prometheus and Grafana monitoring.
- Centralized logs and distributed tracing.
- Security and policy enforcement.

## Architecture Principles

- Specification-Driven Development.
- Infrastructure as Code.
- GitOps.
- Security by Design.
- Automation by Default.
- Observability by Default.

## Repository Structure

| Directory | Purpose |
|---|---|
| `specs/` | Product and technical specifications |
| `infrastructure/` | Terraform, Ansible, and Kubernetes configuration |
| `platform/` | Platform components |
| `applications/` | Application templates and examples |
| `.agents/skills/` | Reusable agent skills |
| `.github/` | CI/CD and repository governance |
| `tests/` | Automated validation |
| `docs/` | Additional documentation |

## Development Methodology

The project follows a Spec-Driven Development lifecycle:

1. Specify
2. Clarify
3. Design
4. Plan
5. Implement
6. Verify
7. Release

See [Project Constitution](specs/constitution.md).

## Project Status

Phase 1 — Specification and Architecture is complete.
Phase 2 — Infrastructure Foundation is complete.
Phase 3 — Kubernetes Platform is complete.
Phase 4 — CI/CD and GitOps is complete.
Phase 5 — Automated Application Onboarding is in progress.
Phase 6 — Observability is in progress.
Phase 7 — Security and Governance is in progress.
Phase 8 — End-to-End Validation is in progress.

## License

To be defined.