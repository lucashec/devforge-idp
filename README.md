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
| `infrastructure/` | Terraform and Ansible |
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

The project is currently in its repository foundation phase.

Infrastructure provisioning and platform component implementation will be introduced in subsequent milestones.

## License

To be defined.