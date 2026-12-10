from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = (
    "specs/phases/phase-3-kubernetes-platform.md",
    "docs/phase-3.md",
    "infrastructure/kubernetes/k3d/config.yaml",
    "infrastructure/kubernetes/traefik/values.yaml",
    "infrastructure/kubernetes/manifests/namespaces-rbac.yaml",
    "infrastructure/kubernetes/storage/local-path-smoke-test.yaml",
    "scripts/bootstrap_k3d.sh",
    "scripts/bootstrap_k3d.ps1",
)


def require(condition, message):
    if not condition:
        raise SystemExit(f"Phase 3 validation failed: {message}")


for relative_path in REQUIRED_FILES:
    require((ROOT / relative_path).is_file(), f"missing {relative_path}")

k3d_config = (ROOT / "infrastructure/kubernetes/k3d/config.yaml").read_text(encoding="utf-8")
require("name: forge" in k3d_config, "K3d cluster must be named forge")
require(re.search(r"^servers:\s*1\s*$", k3d_config, re.MULTILINE), "K3d must have one server")
require(re.search(r"^agents:\s*2\s*$", k3d_config, re.MULTILINE), "K3d must have two agents")
require("network: forge-admin" in k3d_config, "K3d must join the Phase 2 Docker network")
require("80:80" in k3d_config and "443:443" in k3d_config, "HTTP and HTTPS ports must be mapped")
require("--disable=traefik" in k3d_config, "K3s bundled Traefik must be disabled")

manifests = (ROOT / "infrastructure/kubernetes/manifests/namespaces-rbac.yaml").read_text(encoding="utf-8")
for namespace in ("forge-system", "forge-apps", "traefik"):
    require(f"name: {namespace}" in manifests, f"namespace {namespace} is missing")
require("kind: Role\n" in manifests, "application permissions must use a namespace-scoped Role")
require("kind: RoleBinding\n" in manifests, "application RoleBinding is missing")
require("kind: ClusterRole" not in manifests, "application permissions must not be cluster-scoped")
require("resources:\n      - secrets" not in manifests, "application deployer must not receive secret access")

rbac = (ROOT / "infrastructure/kubernetes/manifests/namespaces-rbac.yaml").read_text(encoding="utf-8")
require("namespace: forge-apps" in rbac, "application RBAC must be scoped to forge-apps")

storage = (ROOT / "infrastructure/kubernetes/storage/local-path-smoke-test.yaml").read_text(encoding="utf-8")
require("storageClassName: local-path" in storage, "PVC smoke test must use local-path")

helm_values = (ROOT / "infrastructure/kubernetes/traefik/values.yaml").read_text(encoding="utf-8")
require("kubernetesIngress:" in helm_values, "Traefik Kubernetes ingress provider is not enabled")
require(
    re.search(r"^service:\s*\n\s+spec:\s*\n\s+type:\s+LoadBalancer\s*$", helm_values, re.MULTILINE),
    "Traefik Service type must be configured at service.spec.type",
)

for script_path in ("scripts/bootstrap_k3d.sh", "scripts/bootstrap_k3d.ps1"):
    script = (ROOT / script_path).read_text(encoding="utf-8")
    for required in ("forge-admin", "k3d-forge", "traefik", "local-path"):
        require(required in script, f"{script_path} is missing {required}")

print("Repository Phase 3 validation OK")
