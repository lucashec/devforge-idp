# Forge IDP — Deployment Model

## 1. Environment

Initial target: Local Home Lab.

Runtime:
- Docker
- K3d
- Kubernetes

## 2. Infrastructure Deployment

Terraform provisions the supported infrastructure resources.

Ansible configures foundational services and performs Kubernetes bootstrap operations.

## 3. Platform Deployment

Platform components are deployed through controlled bootstrap automation and GitOps.

ArgoCD manages the continuous reconciliation of Git-managed platform and application resources.

## 4. Application Deployment

Application deployment follows this workflow:

1. Developer pushes source changes.
2. GitHub Actions validates the source and app.yaml contract.
3. Container image is built.
4. Container image is scanned.
5. Image is published to GHCR.
6. GitOps configuration is updated.
7. ArgoCD detects the desired state.
8. Kubernetes deploys the application.
9. Traefik routes application traffic.
10. Observability components collect telemetry.

## 5. Configuration Management

Environment-specific configuration must be separated from reusable application and platform definitions.

Secrets must be injected through approved secret management mechanisms.

## 6. Rollback

Application rollback must be possible through a controlled GitOps change to a previously published image version.

Infrastructure rollback must follow the Terraform state and recovery procedures.

## 7. Deployment Ownership

- Terraform: Infrastructure resources.
- Ansible: Host configuration and bootstrap.
- GitHub Actions: CI and artifact publication.
- ArgoCD: GitOps reconciliation.
- Kubernetes: Workload scheduling and execution.

No resource may be managed concurrently by multiple authoritative controllers.