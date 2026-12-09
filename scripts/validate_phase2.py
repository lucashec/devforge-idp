from pathlib import Path
import json
import os
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = (
    "infrastructure/.env.example",
    "infrastructure/docker-compose.yml",
    "infrastructure/terraform/providers.tf",
    "infrastructure/terraform/variables.tf",
    "infrastructure/terraform/main.tf",
    "infrastructure/terraform/outputs.tf",
    "infrastructure/terraform/modules/docker-network/main.tf",
    "infrastructure/ansible/inventory/local.yml",
    "infrastructure/ansible/playbooks/bootstrap.yml",
    "infrastructure/ansible/roles/docker/tasks/main.yml",
    "infrastructure/ansible/roles/foundation/tasks/main.yml",
    "specs/phases/phase-2-infrastructure-foundation.md",
    "docs/phase-2.md",
)


def require(condition, message):
    if not condition:
        raise SystemExit(f"Phase 2 validation failed: {message}")


for relative_path in REQUIRED_FILES:
    require((ROOT / relative_path).is_file(), f"missing {relative_path}")

env_example = (ROOT / "infrastructure/.env.example").read_text(encoding="utf-8")
require("TECHNITIUM_ADMIN_PASSWORD=" in env_example, "Technitium password placeholder missing")
require("CLOUDFLARE_TUNNEL_TOKEN=" in env_example, "Cloudflare token placeholder missing")

compose = (ROOT / "infrastructure/docker-compose.yml").read_text(encoding="utf-8")
require("external: true" in compose, "Docker network ownership must be Terraform-owned")
require("technitium/dns-server:" in compose, "Technitium service missing")
require("cloudflare/cloudflared:" in compose, "Cloudflare Tunnel service missing")

terraform_files = list((ROOT / "infrastructure/terraform").rglob("*.tf"))
terraform_text = "\n".join(path.read_text(encoding="utf-8") for path in terraform_files)
require("docker_network" in terraform_text, "Terraform Docker network module missing")
require("PLATFORM_DOMAIN" not in terraform_text or "platform_domain" in terraform_text,
        "Terraform must expose platform domain as a variable")

ansible_files = list((ROOT / "infrastructure/ansible").rglob("*"))
ansible_text = "\n".join(
    path.read_text(encoding="utf-8")
    for path in ansible_files
    if path.is_file()
)
require("forge_platform_domain" in ansible_text, "Ansible domain configuration missing")
require("ansible.builtin.service" in ansible_text, "Ansible Docker service role missing")

schema_path = ROOT / "specs/contracts/application.schema.json"
json.loads(schema_path.read_text(encoding="utf-8"))

docker = shutil.which("docker")
if docker:
    compose_env = os.environ.copy()
    compose_env["TECHNITIUM_ADMIN_PASSWORD"] = "validation-only"
    compose_env["CLOUDFLARE_TUNNEL_TOKEN"] = "validation-only"
    compose_check = subprocess.run(
        [
            docker,
            "compose",
            "--env-file",
            "infrastructure/.env.example",
            "-f",
            "infrastructure/docker-compose.yml",
            "config",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env=compose_env,
    )
    require(compose_check.returncode == 0, "Docker Compose config is invalid")

terraform = shutil.which("terraform")
if terraform:
    fmt_check = subprocess.run(
        [terraform, "fmt", "-check", "-recursive", "infrastructure/terraform"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    require(fmt_check.returncode == 0, "Terraform files require formatting")

print("Repository Phase 2 validation OK")
