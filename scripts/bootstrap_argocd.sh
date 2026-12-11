#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ARGOCD_CHART_VERSION="${ARGOCD_CHART_VERSION:-10.20.9}"

for command in kubectl helm; do
  if ! command -v "$command" >/dev/null 2>&1; then
    echo "Required command not found: $command" >&2
    exit 1
  fi
done

context="$(kubectl config current-context)"
if [[ "$context" != "k3d-forge" ]]; then
  echo "Refusing to install Argo CD into context '$context'; expected 'k3d-forge'." >&2
  exit 1
fi

kubectl get nodes
helm repo add argo https://argoproj.github.io/argo-helm --force-update
helm repo update argo
helm upgrade --install argocd argo/argo-cd \
  --version "$ARGOCD_CHART_VERSION" \
  --namespace argocd \
  --create-namespace \
  --wait \
  --timeout 10m

kubectl apply -f "$ROOT_DIR/infrastructure/gitops/bootstrap/forge-root-project.yaml"
kubectl apply -f "$ROOT_DIR/infrastructure/gitops/root-application.yaml"
kubectl wait --for=jsonpath='{.status.sync.status}'=Synced applications.argoproj.io/forge-gitops \
  --namespace argocd \
  --timeout=300s
kubectl get appproject forge-apps --namespace argocd
# Helm --wait checks the workloads; waiting on every Pod also includes completed hook Pods.
kubectl get pods --namespace argocd --output wide

echo "Argo CD installed and GitOps root application synchronized."
