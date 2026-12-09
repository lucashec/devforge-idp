# Product Vision

## Problem Statement

Development teams frequently need to manage infrastructure, container builds, Kubernetes deployments, networking, secrets, and observability independently.

These activities create operational overhead and inconsistent deployment processes.

## Vision

Forge IDP aims to provide a unified platform that abstracts infrastructure complexity and enables developers to deploy and operate applications through declarative configuration.

## Target Experience

A developer should be able to:

1. Create an application repository.
2. Add a Dockerfile and an `app.yaml` contract.
3. Push changes to GitHub.
4. Trigger an automated GitHub Actions workflow.
5. Build and publish a container image.
6. Register the application in the GitOps repository.
7. Allow ArgoCD to deploy the application.
8. Automatically configure namespace, networking, and DNS.
9. Obtain application metrics, logs, and traces.

## Product Goals

- Reduce application onboarding effort.
- Standardize deployment processes.
- Automate infrastructure and platform operations.
- Establish consistent security policies.
- Provide centralized observability.
- Improve developer experience.
- Provide consistent application access through a real domain.
- Automate DNS record management during application onboarding.
- Provide secure internal and external application access.

## Non-Goals

The initial implementation is not intended to replace enterprise cloud providers or become a fully managed public cloud.

The first milestone focuses on a reproducible local environment.

## Initial Platform

- Docker
- Terraform
- Ansible
- K3d
- Namecheap: Domain registration.
- Cloudflare: Public DNS and external access.
- Technitium: Internal DNS.
- Split-horizon DNS.
- Traefik: Reverse proxy and ingress.
- Cloudflare Tunnel: External connectivity.
- Let's Encrypt: TLS certificates.
- GitHub Actions
- GHCR
- ArgoCD
- Helm
- OpenTelemetry
- Prometheus
- Grafana