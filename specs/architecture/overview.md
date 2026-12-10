# Forge IDP — Architecture Overview

## 1. Architecture Goals

- Automate application delivery.
- Separate infrastructure provisioning from application deployment.
- Use Git as the source of truth.
- Standardize application onboarding.
- Provide centralized observability and security controls.

## 2. Logical Architecture

### Infrastructure Plane

Components:
- Docker
- Terraform
- Ansible
- Host networking
- Persistent storage

Responsibilities:
- Provision the local environment.
- Configure foundational services.
- Prepare the Kubernetes runtime.

### Platform Plane

Components:
- K3d
- Kubernetes
- Traefik
- Technitium DNS
- Cloudflare Tunnel
- ArgoCD
- Helm

Responsibilities:
- Run applications.
- Provide networking and service discovery.
- Reconcile GitOps configuration.
- Expose authorized services.

### Delivery Plane

Components:
- GitHub
- GitHub Actions
- GHCR
- Application contract
- GitOps repository

Responsibilities:
- Validate source code and application contracts.
- Build and publish container images.
- Update desired deployment state.
- Trigger GitOps reconciliation.

### Observability and Security Plane

Components:
- OpenTelemetry
- Prometheus
- Grafana
- Loki
- Tempo
- Alertmanager
- Trivy
- Kyverno

Responsibilities:
- Collect telemetry.
- Provide dashboards and alerts.
- Scan artifacts.
- Enforce deployment policies.

The Phase 6 observability stack is managed by Argo CD. OpenTelemetry Collector
accepts application OTLP telemetry and routes metrics to Prometheus, logs to
Loki, and traces to Tempo. Grafana provides the query and dashboard interface;
Prometheus evaluates alert rules and Alertmanager presents firing alerts.
Observability endpoints remain internal to the cluster.

## 3. Application Delivery Flow

Developer
-> GitHub Application Repository
-> GitHub Actions
-> Contract Validation
-> Container Build
-> Image Scan
-> GHCR
-> GitOps Configuration Update
-> ArgoCD
-> Kubernetes
-> Traefik
-> Application

## 4. Architectural Boundaries

Terraform owns infrastructure provisioning.

Ansible owns host configuration and initial platform bootstrap.

ArgoCD owns the continuous reconciliation of resources declared in GitOps.

GitHub Actions owns CI validation, image building, scanning, and publication.

The application onboarding controller or automation workflow owns the transformation of approved application contracts into GitOps configuration.

## 5. Resource Ownership

A Kubernetes resource must have a single authoritative owner.

Ansible must not continuously modify resources managed by ArgoCD.

Terraform must not manage application-level Kubernetes resources that are owned by ArgoCD.

## 6. Evolution

The initial implementation targets Docker and K3d.

The application contract and GitOps model should remain portable to managed Kubernetes environments where practical.