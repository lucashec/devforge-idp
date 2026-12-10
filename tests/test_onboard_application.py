import json
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace

import yaml

from scripts.onboard_application import generate_command, load_contract, validate_source


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "specs/contracts/application.schema.json"
SOURCE_REPOSITORY = "https://github.com/acme/demo-app"
SOURCE_COMMIT = "a" * 40
IMAGE_DIGEST = "sha256:" + "b" * 64


def valid_contract():
    return {
        "apiVersion": "platform.lab/v1",
        "kind": "Application",
        "metadata": {"name": "demo-app", "owner": "team-platform"},
        "spec": {
            "source": {"repository": SOURCE_REPOSITORY, "branch": "main"},
            "runtime": {"type": "container", "port": 8080},
            "build": {"dockerfile": "Dockerfile", "context": "."},
            "deployment": {"namespace": "forge-app-demo-app", "replicas": 2},
            "networking": {
                "enabled": True,
                "exposure": "external",
                "host": "demo.example.com",
            },
            "healthCheck": {"path": "/health"},
        },
    }


class OnboardApplicationTests(unittest.TestCase):
    def write_contract(self, directory, contract):
        path = Path(directory) / "app.yaml"
        path.write_text(yaml.safe_dump(contract), encoding="utf-8")
        return path

    def test_validates_contract_and_source_repository(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_contract(directory, valid_contract())
            contract = load_contract(path, SCHEMA)
            validate_source(contract, SOURCE_REPOSITORY + ".git")

    def test_rejects_namespace_not_derived_from_application_name(self):
        contract = valid_contract()
        contract["spec"]["deployment"]["namespace"] = "forge-app-other"
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_contract(directory, contract)
            with self.assertRaisesRegex(ValueError, "must be 'forge-app-demo-app'"):
                load_contract(path, SCHEMA)

    def test_generates_namespace_deployment_service_ingress_and_argocd_application(self):
        contract = valid_contract()
        with tempfile.TemporaryDirectory() as directory:
            contract_path = self.write_contract(directory, contract)
            gitops_root = Path(directory) / "gitops"
            args = SimpleNamespace(
                contract=contract_path,
                schema=SCHEMA,
                gitops_root=gitops_root,
                source_repository=SOURCE_REPOSITORY,
                source_commit=SOURCE_COMMIT,
                image="ghcr.io/acme/demo-app",
                digest=IMAGE_DIGEST,
                workflow_url="https://github.com/acme/demo-app/actions/runs/10",
                gitops_repository="https://github.com/lucashec/devforge-idp.git",
            )

            generate_command(args)

            workload = gitops_root / "infrastructure/gitops/workloads/demo-app"
            deployment = yaml.safe_load((workload / "deployment.yaml").read_text(encoding="utf-8"))
            ingress = yaml.safe_load((workload / "ingress.yaml").read_text(encoding="utf-8"))
            application = yaml.safe_load(
                (
                    gitops_root
                    / "infrastructure/gitops/registry/applications/demo-app.yaml"
                ).read_text(encoding="utf-8")
            )
            dns = json.loads(
                (
                    gitops_root / "infrastructure/gitops/dns/demo-app.json"
                ).read_text(encoding="utf-8")
            )

            self.assertEqual(
                f"ghcr.io/acme/demo-app@{IMAGE_DIGEST}",
                deployment["spec"]["template"]["spec"]["containers"][0]["image"],
            )
            self.assertEqual("forge-app-demo-app", deployment["metadata"]["namespace"])
            self.assertEqual("demo.example.com", ingress["spec"]["rules"][0]["host"])
            self.assertEqual("forge-apps", application["spec"]["project"])
            self.assertEqual(IMAGE_DIGEST, dns["imageDigest"])
            self.assertTrue(dns["provisioning"]["public"])

    def test_rejects_a_source_repository_mismatch(self):
        contract = valid_contract()
        with self.assertRaisesRegex(ValueError, "must match the triggering repository"):
            validate_source(contract, "https://github.com/other/repository")

    def test_rejects_build_paths_that_escape_the_repository(self):
        contract = valid_contract()
        contract["spec"]["build"]["context"] = "../outside"
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_contract(directory, contract)
            with self.assertRaisesRegex(ValueError, "repository-relative POSIX path"):
                load_contract(path, SCHEMA)

    def test_includes_sealed_pull_secret_and_deployment_reference(self):
        contract = valid_contract()
        contract["spec"]["deployment"]["imagePullSecretName"] = "ghcr-pull"
        with tempfile.TemporaryDirectory() as directory:
            contract_path = self.write_contract(directory, contract)
            gitops_root = Path(directory) / "gitops"
            workload = gitops_root / "infrastructure/gitops/workloads/demo-app"
            workload.mkdir(parents=True)
            (workload / "ghcr-pull.sealedsecret.yaml").write_text(
                "apiVersion: bitnami.com/v1alpha1\n"
                "kind: SealedSecret\n"
                "metadata:\n"
                "  name: ghcr-pull\n",
                encoding="utf-8",
            )
            args = SimpleNamespace(
                contract=contract_path,
                schema=SCHEMA,
                gitops_root=gitops_root,
                source_repository=SOURCE_REPOSITORY,
                source_commit=SOURCE_COMMIT,
                image="ghcr.io/acme/demo-app",
                digest=IMAGE_DIGEST,
                workflow_url="https://github.com/acme/demo-app/actions/runs/10",
                gitops_repository="https://github.com/lucashec/devforge-idp.git",
            )

            generate_command(args)

            deployment = yaml.safe_load(
                (workload / "deployment.yaml").read_text(encoding="utf-8")
            )
            kustomization = yaml.safe_load(
                (workload / "kustomization.yaml").read_text(encoding="utf-8")
            )
            self.assertEqual(
                [{"name": "ghcr-pull"}],
                deployment["spec"]["template"]["spec"]["imagePullSecrets"],
            )
            self.assertIn("ghcr-pull.sealedsecret.yaml", kustomization["resources"])

    def test_rejects_contracts_that_allow_root_containers(self):
        contract = valid_contract()
        contract["spec"]["security"] = {"runAsNonRoot": False}
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_contract(directory, contract)
            with self.assertRaisesRegex(ValueError, "True was expected"):
                load_contract(path, SCHEMA)


if __name__ == "__main__":
    unittest.main()
