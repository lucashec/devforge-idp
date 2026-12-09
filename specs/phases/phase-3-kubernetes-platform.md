# Phase 3 — Kubernetes Platform

## Goal

Provide a reproducible local K3d cluster with Traefik ingress, platform
namespaces, limited application deployment permissions, and persistent storage.

## Architecture and Ownership

- K3d creates the Kubernetes cluster on the Terraform-managed `forge-admin`
  Docker network.
- K3s' bundled Traefik is disabled; the pinned Traefik Helm chart owns ingress.
- Kubernetes manifests in this repository own the initial namespaces and
  application deployment role.
- K3s' `local-path` StorageClass is the initial local persistent-volume
  provisioner. It is not replaced by a second provisioner.
- Terraform continues to own the shared Docker network. Kubernetes resources
  are not managed by Terraform.

## Deliverables

- Versioned K3d cluster configuration with HTTP/HTTPS host port mappings.
- Repeatable bootstrap commands for macOS/Linux and Windows PowerShell.
- Traefik Helm values and pinned chart version.
- `forge-system`, `forge-apps`, and `traefik` namespaces.
- A namespace-scoped application deployment Role and ServiceAccount.
- Persistent-volume claim smoke-test manifest using `local-path`.
- Setup, verification, and teardown documentation.

## Acceptance Criteria

- Bootstrap refuses to run without Docker, K3d, kubectl, Helm, and the
  Phase 2 `forge-admin` network.
- Re-running bootstrap does not create a duplicate cluster or duplicate
  Kubernetes resources.
- The K3d context is `k3d-forge`, with one server and two agents.
- HTTP and HTTPS are mapped through the K3d load balancer to host ports 80/443.
- Traefik reaches Ready and serves ingress resources.
- The application deployer permissions are restricted to `forge-apps`.
- A PVC can bind through the K3s `local-path` StorageClass.
- Cluster deletion is documented and does not silently remove Phase 2 data.

