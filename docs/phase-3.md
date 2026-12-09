# Phase 3 — Kubernetes Platform Runbook

## Prerequisites

- Complete the Phase 2 Terraform step so the `forge-admin` Docker network exists.
- Docker Engine, K3d, kubectl, and Helm installed and available on `PATH`.
- Host ports 80 and 443 available.

The K3d cluster uses one server and two agents. K3s' bundled Traefik is
disabled; the pinned Traefik Helm chart is installed by the bootstrap script.
The cluster uses K3s' `local-path` StorageClass for local persistent volumes.
The bootstrap defaults to K3s image `rancher/k3s:v1.37.3-k3s1` and Traefik
chart version `43.1.0`. Both versions are pinned and can be overridden through
environment variables.

## Bootstrap

### macOS and Linux

```sh
export K3S_IMAGE=rancher/k3s:v1.37.3-k3s1
# Optional: override the pinned chart version used by the bootstrap.
export TRAEFIK_CHART_VERSION=43.1.0
bash scripts/bootstrap_k3d.sh
```

### Windows PowerShell

```powershell
$env:K3S_IMAGE = "rancher/k3s:v1.37.3-k3s1"
# Optional: override the pinned chart version used by the bootstrap.
$env:TRAEFIK_CHART_VERSION = "43.1.0"
.\scripts\bootstrap_k3d.ps1
```

Use an explicit K3s image version supported by your Docker host when overriding
the default. The bootstrap does not silently select a moving `latest` tag.

## Verify

### macOS and Linux

```sh
kubectl config current-context
kubectl get nodes -o wide
kubectl get namespaces
kubectl get pods --namespace traefik
kubectl get ingressclass
kubectl get storageclass
```

### Windows PowerShell

```powershell
kubectl config current-context
kubectl get nodes -o wide
kubectl get namespaces
kubectl get pods --namespace traefik
kubectl get ingressclass
kubectl get storageclass
```

The current context should be `k3d-forge`; all three nodes and the Traefik pod
should be Ready. The `local-path` StorageClass should be present.

Test persistent storage by creating the smoke-test claim:

```sh
kubectl apply -f infrastructure/kubernetes/storage/local-path-smoke-test.yaml
kubectl wait --for=jsonpath='{.status.phase}'=Bound pvc/local-path-smoke-test --namespace forge-system --timeout=120s
```

The equivalent PowerShell commands are:

```powershell
kubectl apply -f infrastructure\kubernetes\storage\local-path-smoke-test.yaml
kubectl wait --for=jsonpath='{.status.phase}'=Bound pvc/local-path-smoke-test --namespace forge-system --timeout=120s
```

Remove the smoke-test claim when done:

```sh
kubectl delete -f infrastructure/kubernetes/storage/local-path-smoke-test.yaml
```

```powershell
kubectl delete -f infrastructure\kubernetes\storage\local-path-smoke-test.yaml
```

The `application-deployer` ServiceAccount can manage Deployments, Services,
ConfigMaps, and Ingresses only in `forge-apps`. It cannot read Secrets or
modify cluster-scoped resources.

## Teardown

This removes the K3d cluster and its local cluster data. It does not remove the
Phase 2 Docker network or Technitium data.

```sh
k3d cluster delete forge
```

```powershell
k3d cluster delete forge
```
