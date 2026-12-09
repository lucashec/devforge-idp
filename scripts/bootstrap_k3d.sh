#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
K3S_IMAGE="${K3S_IMAGE:-rancher/k3s:v1.37.3-k3s1}"
TRAEFIK_CHART_VERSION="${TRAEFIK_CHART_VERSION:-43.1.0}"

for command in docker k3d kubectl helm; do
  if ! command -v "$command" >/dev/null 2>&1; then
    echo "Required command not found: $command" >&2
    exit 1
  fi
done

if [[ "$K3S_IMAGE" != rancher/k3s:* ]]; then
  echo "K3S_IMAGE must be an explicit rancher/k3s:<version> image." >&2
  exit 1
fi

docker info >/dev/null
if ! docker network inspect forge-admin >/dev/null 2>&1; then
  echo "Docker network forge-admin is missing; apply the Phase 2 Terraform first." >&2
  exit 1
fi

if ! k3d cluster list -o json | grep -Eq '"name"[[:space:]]*:[[:space:]]*"forge"'; then
  k3d cluster create --config "$ROOT_DIR/infrastructure/kubernetes/k3d/config.yaml" --image "$K3S_IMAGE" --wait
fi

kubectl config use-context k3d-forge
kubectl wait --for=condition=Ready nodes --all --timeout=180s
kubectl apply -f "$ROOT_DIR/infrastructure/kubernetes/manifests/namespaces-rbac.yaml"

helm repo add traefik https://traefik.github.io/charts --force-update
helm repo update traefik
helm upgrade --install traefik traefik/traefik \
  --version "$TRAEFIK_CHART_VERSION" \
  --namespace traefik \
  --values "$ROOT_DIR/infrastructure/kubernetes/traefik/values.yaml" \
  --wait \
  --timeout 5m

kubectl wait --for=condition=Ready pods --all --namespace traefik --timeout=180s
kubectl get storageclass local-path

echo "K3d cluster and Traefik bootstrap completed."
