from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
GITOPS = ROOT / "infrastructure/gitops"
REGISTRY = GITOPS / "registry"


def require(condition, message):
    if not condition:
        raise SystemExit(f"Phase 7 validation failed: {message}")


required_files = (
    "specs/phases/phase-7-security-governance.md",
    "docs/phase-7.md",
    "infrastructure/gitops/registry/projects/forge-security.yaml",
    "infrastructure/gitops/registry/projects/forge-security-policies.yaml",
    "infrastructure/gitops/registry/applications/forge-security-sealed-secrets.yaml",
    "infrastructure/gitops/registry/applications/forge-security-kyverno.yaml",
    "infrastructure/gitops/registry/applications/forge-security-policies.yaml",
    "infrastructure/gitops/security/policies/forge-app-pod-baseline.yaml",
)
for relative_path in required_files:
    require((ROOT / relative_path).is_file(), f"missing {relative_path}")

project = yaml.safe_load(
    (REGISTRY / "projects/forge-security.yaml").read_text(encoding="utf-8")
)
require(project["kind"] == "AppProject", "security project is not an AppProject")
require(project["metadata"]["name"] == "forge-security", "wrong project name")
require(
    {destination["namespace"] for destination in project["spec"]["destinations"]}
    == {"forge-security", "kyverno"},
    "security project destinations must be limited to controller namespaces",
)
require(
    "https://github.com/lucashec/devforge-idp.git"
    not in project["spec"]["sourceRepos"],
    "security chart project must not permit Git-hosted cluster resources",
)
cluster_resources = {
    (resource["group"], resource["kind"])
    for resource in project["spec"]["clusterResourceWhitelist"]
}
require(
    {
        ("", "Namespace"),
        ("apiextensions.k8s.io", "CustomResourceDefinition"),
        ("rbac.authorization.k8s.io", "ClusterRole"),
        ("rbac.authorization.k8s.io", "ClusterRoleBinding"),
    }.issubset(cluster_resources),
    "security project cluster resource permissions are incomplete",
)
policy_project = yaml.safe_load(
    (REGISTRY / "projects/forge-security-policies.yaml").read_text(
        encoding="utf-8"
    )
)
require(
    policy_project["spec"]["sourceRepos"]
    == ["https://github.com/lucashec/devforge-idp.git"],
    "policy project must use only the platform GitOps repository",
)
require(
    policy_project["spec"]["clusterResourceWhitelist"]
    == [{"group": "policies.kyverno.io", "kind": "ValidatingPolicy"}],
    "policy project must only manage Kyverno ValidatingPolicies cluster-wide",
)
require(
    policy_project["spec"]["namespaceResourceWhitelist"] == [],
    "policy project must not manage namespaced resources",
)

expected_apps = {
    "forge-security-sealed-secrets.yaml": (
        "https://bitnami.github.io/sealed-secrets",
        "sealed-secrets",
        "2.22.0",
        "forge-security",
    ),
    "forge-security-kyverno.yaml": (
        "https://kyverno.github.io/kyverno",
        "kyverno",
        "3.10.0",
        "kyverno",
    ),
}
for filename, expected in expected_apps.items():
    app = yaml.safe_load(
        (REGISTRY / "applications" / filename).read_text(encoding="utf-8")
    )
    source = app["spec"]["source"]
    require(app["kind"] == "Application", f"{filename} is not an Application")
    require(app["spec"]["project"] == "forge-security", f"{filename} uses the wrong project")
    require(
        (source["repoURL"], source["chart"], source["targetRevision"],
         app["spec"]["destination"]["namespace"]) == expected,
        f"{filename} chart or destination is incorrect",
    )
    require(
        app["spec"]["syncPolicy"]["automated"]["selfHeal"],
        f"{filename} must self-heal",
    )
    require(
        "CreateNamespace=true" in app["spec"]["syncPolicy"]["syncOptions"],
        f"{filename} must create its destination namespace",
    )

sealed_app = yaml.safe_load(
    (
        REGISTRY
        / "applications/forge-security-sealed-secrets.yaml"
    ).read_text(encoding="utf-8")
)
require(
    yaml.safe_load(sealed_app["spec"]["source"]["helm"]["values"])[
        "fullnameOverride"
    ] == "sealed-secrets-controller",
    "Sealed Secrets controller name must match the runbook",
)

policy_app = yaml.safe_load(
    (REGISTRY / "applications/forge-security-policies.yaml").read_text(
        encoding="utf-8"
    )
)
require(
    policy_app["spec"]["source"]["path"]
    == "infrastructure/gitops/security/policies",
    "policy Application source path is incorrect",
)
require(
    policy_app["spec"]["project"] == "forge-security-policies",
    "policy Application must use the restricted policy project",
)
require(
    "SkipDryRunOnMissingResource=true"
    in policy_app["spec"]["syncPolicy"]["syncOptions"],
    "policy Application must tolerate initial Kyverno CRD installation",
)

policy = yaml.safe_load(
    (
        GITOPS
        / "security/policies/forge-app-pod-baseline.yaml"
    ).read_text(encoding="utf-8")
)
require(
    (policy["apiVersion"], policy["kind"], policy["metadata"]["name"])
    == ("policies.kyverno.io/v1", "ValidatingPolicy", "forge-app-pod-baseline"),
    "Kyverno policy must use the stable ValidatingPolicy API",
)
require(
    policy["spec"]["validationActions"] == ["Deny"],
    "application baseline violations must be denied",
)
require(
    any(
        "request.namespace.startsWith('forge-app-')" in condition["expression"]
        for condition in policy["spec"]["matchConditions"]
    ),
    "Kyverno policy must be scoped to generated application namespaces",
)
require(
    len(policy["spec"]["validations"]) >= 4,
    "Kyverno policy must cover images, containers, and pod security context",
)

app_project = yaml.safe_load(
    (REGISTRY / "projects/forge-apps.yaml").read_text(encoding="utf-8")
)
require(
    all(
        not (
            resource.get("group") == ""
            and resource.get("kind") == "Secret"
        )
        for resource in app_project["spec"].get("namespaceResourceWhitelist", [])
    ),
    "application AppProject must not allow Secrets",
)
require(
    any(
        resource.get("group") == "bitnami.com"
        and resource.get("kind") == "SealedSecret"
        for resource in app_project["spec"].get("namespaceResourceWhitelist", [])
    ),
    "application AppProject must allow encrypted SealedSecrets",
)

rbac_manifests = list(
    yaml.safe_load_all(
        (
            ROOT
            / "infrastructure/kubernetes/manifests/namespaces-rbac.yaml"
        ).read_text(encoding="utf-8")
    )
)
deployer_role = next(
    (
        resource
        for resource in rbac_manifests
        if resource.get("kind") == "Role"
        and resource.get("metadata", {}).get("name") == "application-deployer"
    ),
    None,
)
require(deployer_role is not None, "application deployer must use a namespace-scoped Role")
require(
    deployer_role["metadata"]["namespace"] == "forge-apps",
    "application deployer Role must remain restricted to forge-apps",
)
require(
    all(
        "secrets" not in rule.get("resources", [])
        and "*" not in rule.get("resources", [])
        for rule in deployer_role["rules"]
    ),
    "application deployer must not receive Secret or wildcard resource access",
)

schema = yaml.safe_load(
    (ROOT / "specs/contracts/application.schema.json").read_text(encoding="utf-8")
)
require(
    schema["properties"]["spec"]["properties"]["security"]["properties"][
        "runAsNonRoot"
    ]["const"] is True,
    "application contract must not permit running as root",
)
require(
    "imagePullSecretName"
    in schema["properties"]["spec"]["properties"]["deployment"]["properties"],
    "application contract must support a named SealedSecret pull credential",
)

workflow = (
    ROOT / ".github/workflows/application-ci.yml"
).read_text(encoding="utf-8")
caller_workflow = (
    ROOT / ".github/workflows/application-onboarding.yml"
).read_text(encoding="utf-8")
require("aquasecurity/trivy-action@ed142fd0673e97e23eac54620cfb913e5ce36c25" in workflow,
        "Trivy action must be pinned to the reviewed v0.36.0 commit")
require("needs: [validate, scan]" in workflow,
        "publication must depend on successful validation and image scanning")
require("severity: HIGH,CRITICAL" in workflow,
        "Trivy must gate HIGH and CRITICAL vulnerabilities")
require("actions/upload-artifact@v4" in workflow and "actions/download-artifact@v4" in workflow,
        "the scanned image must be transferred to the publication job")
require("docker save --output image.tar" in workflow,
        "the scanned image must be preserved for publication")
require("docker load --input image.tar" in workflow,
        "publication must use the exact image that passed the scan")
require("actions/attest@1e69f48acb82d1966a394da916b4c1698aa569d6" in workflow,
        "published image provenance attestation is missing")
require(workflow.count("actions/attest@1e69f48acb82d1966a394da916b4c1698aa569d6") == 2,
        "published image SBOM attestation is missing")
require("attestations: write" in workflow and "id-token: write" in workflow,
        "attestation permissions are missing")
require("attestations: write" in caller_workflow and "id-token: write" in caller_workflow,
        "reusable workflow caller must grant attestation permissions")

print("Repository Phase 7 validation OK")
