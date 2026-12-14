from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise SystemExit(f"Phase 8 validation failed: {message}")


required_files = (
    "specs/phases/phase-8-end-to-end-validation.md",
    "docs/phase-8.md",
    "scripts/test_phase8_e2e.py",
    "tests/test_phase8_e2e.py",
)
for relative_path in required_files:
    require((ROOT / relative_path).is_file(), f"missing {relative_path}")

runner = (ROOT / "scripts/test_phase8_e2e.py").read_text(encoding="utf-8")
for required in (
    'KUBECTL_CONTEXT = "k3d-forge"',
    "forge-observability-prometheus",
    "forge-security-sealed-secrets",
    "verify_workload",
    "verify_observability_storage",
    "verify_grafana",
    "verify_dns_and_tls",
    "forge_phase8_e2e_signal",
    "forge-phase8-e2e",
    "ForgeCollectorMetricExportFailures",
    'parser.add_argument("--application", required=True',
    'parser.add_argument("--hostname", required=True',
):
    require(required in runner, f"live test runner is missing {required}")
require(
    "kubectl apply" not in runner and "kubectl delete" not in runner,
    "live verification runner must not mutate workload resources",
)

workflow = yaml.safe_load(
    (ROOT / ".github/workflows/repository-validation.yml").read_text(
        encoding="utf-8"
    )
)
steps = workflow["jobs"]["validate"]["steps"]
run_commands = [step.get("run", "") for step in steps]
require(
    any("scripts/validate_phase8.py" in command for command in run_commands),
    "repository workflow must run the static Phase 8 validator",
)
require(
    any("tests" in command and "unittest" in command for command in run_commands),
    "repository workflow must run the Phase 8 unit tests",
)
require(
    not any("test_phase8_e2e.py" in command for command in run_commands),
    "live K3d checks must not run in the hosted repository validation job",
)

runbook = (ROOT / "docs/phase-8.md").read_text(encoding="utf-8")
for required in (
    "python scripts/test_phase8_e2e.py",
    "disposable",
    "Sealed Secrets",
    "backup",
    "DNS",
    "TLS",
    "K3d",
):
    require(required.lower() in runbook.lower(), f"Phase 8 runbook is missing {required}")

phase_spec = (
    ROOT / "specs/phases/phase-8-end-to-end-validation.md"
).read_text(encoding="utf-8")
require("Phase 8 remains In Progress" in phase_spec,
        "Phase 8 must remain in progress until runtime acceptance")
print("Repository Phase 8 validation OK")
