from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = (
    "specs/phases/phase-4-cicd-gitops.md",
    "docs/phase-4.md",
    ".github/workflows/application-ci.yml",
    "specs/templates/application-ci.yml",
    "infrastructure/gitops/README.md",
    "infrastructure/gitops/registry/projects/forge-apps.yaml",
    "infrastructure/gitops/registry/applications/README.md",
    "infrastructure/gitops/bootstrap/forge-root-project.yaml",
    "infrastructure/gitops/root-application.yaml",
    "infrastructure/gitops/environments/local/README.md",
    "scripts/bootstrap_argocd.sh",
    "scripts/bootstrap_argocd.ps1",
)


def require(condition, message):
    if not condition:
        raise SystemExit(f"Phase 4 validation failed: {message}")


for relative_path in REQUIRED_FILES:
    require((ROOT / relative_path).is_file(), f"missing {relative_path}")

workflow = (ROOT / ".github/workflows/application-ci.yml").read_text(encoding="utf-8")
require("workflow_call:" in workflow, "application CI must be reusable")
require("contents: read" in workflow, "workflow must have read-only contents permission")
require("packages: write" in workflow, "image publish job must have GHCR permission")
require("if: github.event_name != 'pull_request'" in workflow, "pull requests must not publish")
require(
    "needs: [validate, scan]" in workflow,
    "publication must depend on input validation and image scanning",
)
require("sha-${{ github.sha }}" in workflow, "published image must use a source SHA tag")
require("digest: ${{ steps.push.outputs.digest }}" in workflow, "published digest output is missing")
require(
    "value: ${{ jobs.publish.outputs.image }}" in workflow,
    "reusable workflow image output is missing",
)

project = (ROOT / "infrastructure/gitops/registry/projects/forge-apps.yaml").read_text(encoding="utf-8")
require("https://github.com/lucashec/devforge-idp.git" in project, "AppProject source repository is incorrect")
require("namespace: forge-app-*" in project, "AppProject destination must restrict generated app namespaces")
require("kind: Namespace" in project, "AppProject must allow generated app namespaces")
require("kind: Secret" not in project, "AppProject must not allow Secrets")

root_project = (
    ROOT / "infrastructure/gitops/bootstrap/forge-root-project.yaml"
).read_text(encoding="utf-8")
require("name: forge-root" in root_project, "bootstrap AppProject is missing")
require("clusterResourceWhitelist: []" in root_project, "root AppProject must deny cluster resources")
require("kind: Application" in root_project and "kind: AppProject" in root_project,
        "root AppProject must only allow registry resource kinds")

for script_path in ("scripts/bootstrap_argocd.sh", "scripts/bootstrap_argocd.ps1"):
    script = (ROOT / script_path).read_text(encoding="utf-8")
    require("10.20.9" in script, f"{script_path} must pin the Argo CD Helm chart")
    require("k3d-forge" in script, f"{script_path} must guard the destination context")
    require("root-application.yaml" in script, f"{script_path} must apply the GitOps root Application")
    require("forge-root-project.yaml" in script, f"{script_path} must apply the restricted root project")

template = (ROOT / "specs/templates/application-ci.yml").read_text(encoding="utf-8")
require("packages: write" in template, "caller template must permit GHCR publishing")
require("lucashec/devforge-idp/.github/workflows/application-ci.yml" in template,
        "caller template must reference the reusable application workflow")

print("Repository Phase 4 validation OK")
