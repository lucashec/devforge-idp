from pathlib import Path
import json


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = (
    "specs/phases/phase-5-automated-onboarding.md",
    "docs/phase-5.md",
    "specs/contracts/application.schema.json",
    ".github/workflows/application-onboarding.yml",
    "specs/templates/application-onboarding.yml",
    "requirements-onboarding.txt",
    "scripts/onboard_application.py",
    "infrastructure/gitops/root-application.yaml",
    "infrastructure/gitops/bootstrap/forge-root-project.yaml",
    "infrastructure/gitops/registry/projects/forge-apps.yaml",
)


def require(condition, message):
    if not condition:
        raise SystemExit(f"Phase 5 validation failed: {message}")


for relative_path in REQUIRED_FILES:
    require((ROOT / relative_path).is_file(), f"missing {relative_path}")

schema = json.loads(
    (ROOT / "specs/contracts/application.schema.json").read_text(encoding="utf-8")
)
require(
    schema["properties"]["metadata"]["properties"]["name"]["maxLength"] == 53,
    "application name must leave room for the forge-app- namespace prefix",
)
require(
    schema["properties"]["spec"]["properties"]["deployment"]["properties"]["namespace"]["pattern"].startswith(
        "^forge-app-"
    ),
    "application namespaces must use the forge-app- prefix",
)

workflow = (ROOT / ".github/workflows/application-onboarding.yml").read_text(encoding="utf-8")
for required in (
    "workflow_call:",
    "GITOPS_TOKEN:",
    "needs: validate",
    "github.event_name != 'pull_request'",
    "onboard_application.py generate",
    "peter-evans/create-pull-request@v7",
    "packages: write",
):
    require(required in workflow, f"onboarding workflow is missing {required}")

generator = (ROOT / "scripts/onboard_application.py").read_text(encoding="utf-8")
for required in (
    "Draft202012Validator",
    "validate_source",
    '"kind": "Namespace"',
    '"kind": "Deployment"',
    '"kind": "Service"',
    '"kind": "Ingress"',
    '"kind": "Application"',
    '"imagePullSecrets"',
    "*.sealedsecret.yaml",
    "DIGEST_PATTERN",
    "infrastructure/gitops/dns",
):
    require(required in generator, f"application generator is missing {required}")

root_application = (ROOT / "infrastructure/gitops/root-application.yaml").read_text(encoding="utf-8")
require("path: infrastructure/gitops/registry" in root_application, "root app registry path is missing")
require("recurse: true" in root_application, "root app must recursively reconcile app registrations")
require("project: forge-root" in root_application, "root app must use the restricted bootstrap project")

project = (
    ROOT / "infrastructure/gitops/registry/projects/forge-apps.yaml"
).read_text(encoding="utf-8")
require("namespace: forge-app-*" in project, "AppProject must restrict application namespaces")
require("kind: Namespace" in project, "AppProject must permit generated namespaces")
require("kind: Secret" not in project, "AppProject must not manage Kubernetes Secrets")
require(
    "group: bitnami.com\n      kind: SealedSecret" in project,
    "AppProject must allow encrypted SealedSecrets",
)

print("Repository Phase 5 validation OK")
