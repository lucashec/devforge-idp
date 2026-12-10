import argparse
import json
from pathlib import Path, PurePosixPath
import re
import sys

import jsonschema
import yaml


ROOT = Path(__file__).resolve().parents[1]
APP_NAME_PATTERN = re.compile(r"^[a-z0-9]([-a-z0-9]*[a-z0-9])?$")
HOST_LABEL_PATTERN = re.compile(r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$")
IMAGE_PATTERN = re.compile(r"^ghcr\.io/[a-z0-9-]+/[a-z0-9]([a-z0-9-]*[a-z0-9])?$")
DIGEST_PATTERN = re.compile(r"^sha256:[a-f0-9]{64}$")


def fail(message):
    raise ValueError(message)


def load_contract(contract_path, schema_path):
    try:
        contract = yaml.safe_load(Path(contract_path).read_text(encoding="utf-8"))
        schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, yaml.YAMLError) as error:
        fail(f"Unable to read application contract or schema: {error}")

    validator = jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker())
    errors = sorted(validator.iter_errors(contract), key=lambda error: list(error.absolute_path))
    if errors:
        details = "; ".join(
            f"{'.'.join(str(part) for part in error.absolute_path) or '<root>'}: {error.message}"
            for error in errors
        )
        fail(f"Application contract does not match the schema: {details}")

    application_name = contract["metadata"]["name"]
    if not APP_NAME_PATTERN.fullmatch(application_name):
        fail("metadata.name must be a lowercase DNS-compatible application name")
    owner = contract["metadata"]["owner"]
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9_.-]*[A-Za-z0-9])?", owner):
        fail("metadata.owner must be a valid label value")
    source_branch = contract["spec"]["source"]["branch"]
    if (
        "\n" in source_branch
        or "\r" in source_branch
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]*", source_branch)
    ):
        fail("spec.source.branch must be a valid single-line branch name")
    expected_namespace = f"forge-app-{application_name}"
    if len(expected_namespace) > 63:
        fail("metadata.name is too long to form a Kubernetes namespace")
    if contract["spec"]["deployment"]["namespace"] != expected_namespace:
        fail(f"spec.deployment.namespace must be '{expected_namespace}'")

    build = contract["spec"]["build"]
    for field in ("dockerfile", "context"):
        value = build[field]
        path = PurePosixPath(value)
        if (
            path.is_absolute()
            or ".." in path.parts
            or "\\" in value
            or "\n" in value
            or "\r" in value
        ):
            fail(f"spec.build.{field} must be a repository-relative POSIX path without '..'")

    networking = contract["spec"]["networking"]
    if networking["enabled"]:
        host = networking["host"]
        if len(host) > 253 or any(
            not HOST_LABEL_PATTERN.fullmatch(label) or len(label) > 63
            for label in host.split(".")
        ):
            fail("spec.networking.host must be a valid lowercase DNS hostname")

    return contract


def validate_source(contract, expected_repository):
    actual = contract["spec"]["source"]["repository"].rstrip("/").removesuffix(".git").lower()
    expected = expected_repository.rstrip("/").removesuffix(".git").lower()
    if actual != expected:
        fail(f"spec.source.repository must match the triggering repository ({expected_repository})")


def write_yaml(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(value, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
        newline="\n",
    )


def validate_command(args):
    contract = load_contract(args.contract, args.schema)
    if args.expected_repository:
        validate_source(contract, args.expected_repository)

    if args.github_output:
        build = contract["spec"]["build"]
        spec = contract["spec"]
        networking = spec["networking"]
        with Path(args.github_output).open("a", encoding="utf-8", newline="\n") as output:
            output.write(f"application_name={contract['metadata']['name']}\n")
            output.write(f"dockerfile={build['dockerfile']}\n")
            output.write(f"build_context={build['context']}\n")
            output.write(f"namespace={spec['deployment']['namespace']}\n")
            output.write(f"source_repository={spec['source']['repository']}\n")
            output.write(f"source_branch={spec['source']['branch']}\n")
            output.write(f"exposure={networking['exposure']}\n")
            output.write(f"host={networking.get('host', '')}\n")
            output.write(f"contract_version={contract['apiVersion']}\n")
    else:
        print(f"Application contract '{contract['metadata']['name']}' is valid.")


def resource_labels(name, owner):
    return {
        "app.kubernetes.io/name": name,
        "app.kubernetes.io/part-of": "forge-idp",
        "app.kubernetes.io/managed-by": "forge-onboarding",
        "app.kubernetes.io/owner": owner,
    }


def generate_command(args):
    contract = load_contract(args.contract, args.schema)
    validate_source(contract, args.source_repository)

    metadata = contract["metadata"]
    spec = contract["spec"]
    name = metadata["name"]
    namespace = spec["deployment"]["namespace"]
    image = args.image.lower()
    if not IMAGE_PATTERN.fullmatch(image):
        fail("image must be a lowercase ghcr.io/<owner>/<name> reference")
    if not DIGEST_PATTERN.fullmatch(args.digest):
        fail("image digest must have the form sha256:<64 lowercase hexadecimal characters>")
    if not re.fullmatch(r"[a-f0-9]{40,64}", args.source_commit):
        fail("source commit must be a 40-64 character hexadecimal git SHA")

    labels = resource_labels(name, metadata["owner"])
    runtime = spec["runtime"]
    deployment = spec["deployment"]
    security = spec.get("security", {})
    container = {
        "name": name,
        "image": f"{image}@{args.digest}",
        "imagePullPolicy": "IfNotPresent",
        "ports": [{"name": "http", "containerPort": runtime["port"], "protocol": "TCP"}],
        "securityContext": {
            "allowPrivilegeEscalation": False,
            "capabilities": {"drop": ["ALL"]},
            "runAsNonRoot": security.get("runAsNonRoot", True),
            "readOnlyRootFilesystem": security.get("readOnlyRootFilesystem", True),
        },
    }

    resources = spec.get("resources", {})
    if resources:
        container["resources"] = resources

    health_check = spec.get("healthCheck", {})
    if health_check.get("path"):
        probe = {
            "httpGet": {
                "path": health_check["path"],
                "port": health_check.get("port", runtime["port"]),
            },
            "periodSeconds": 10,
            "timeoutSeconds": 2,
            "failureThreshold": 3,
        }
        container["readinessProbe"] = probe
        container["livenessProbe"] = dict(probe)

    workload_dir = Path(args.gitops_root) / "infrastructure/gitops/workloads" / name
    registry_dir = Path(args.gitops_root) / "infrastructure/gitops/registry/applications"

    namespace_manifest = {
        "apiVersion": "v1",
        "kind": "Namespace",
        "metadata": {
            "name": namespace,
            "labels": {
                "app.kubernetes.io/part-of": "forge-idp",
                "app.kubernetes.io/managed-by": "forge-onboarding",
                "platform.forge.dev/owner": metadata["owner"],
            },
        },
    }
    pod_spec = {
        "containers": [container],
        "securityContext": {"seccompProfile": {"type": "RuntimeDefault"}},
    }
    image_pull_secret_name = deployment.get("imagePullSecretName")
    if image_pull_secret_name:
        pod_spec["imagePullSecrets"] = [{"name": image_pull_secret_name}]

    deployment_manifest = {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {"name": name, "namespace": namespace, "labels": labels},
        "spec": {
            "replicas": deployment.get("replicas", 1),
            "strategy": {"type": "RollingUpdate"},
            "selector": {"matchLabels": {"app.kubernetes.io/name": name}},
            "template": {
                "metadata": {"labels": {"app.kubernetes.io/name": name}},
                "spec": pod_spec,
            },
        },
    }
    service_manifest = {
        "apiVersion": "v1",
        "kind": "Service",
        "metadata": {"name": name, "namespace": namespace, "labels": labels},
        "spec": {
            "type": "ClusterIP",
            "selector": {"app.kubernetes.io/name": name},
            "ports": [
                {
                    "name": "http",
                    "port": runtime["port"],
                    "targetPort": "http",
                    "protocol": "TCP",
                }
            ],
        },
    }

    resources_list = ["namespace.yaml", "deployment.yaml", "service.yaml"]
    write_yaml(workload_dir / "namespace.yaml", namespace_manifest)
    write_yaml(workload_dir / "deployment.yaml", deployment_manifest)
    write_yaml(workload_dir / "service.yaml", service_manifest)

    networking = spec["networking"]
    if networking["enabled"]:
        ingress = {
            "apiVersion": "networking.k8s.io/v1",
            "kind": "Ingress",
            "metadata": {
                "name": name,
                "namespace": namespace,
                "labels": labels,
                "annotations": {
                    "platform.forge.dev/exposure": networking["exposure"],
                    "platform.forge.dev/source-repository": spec["source"]["repository"],
                },
            },
            "spec": {
                "ingressClassName": "traefik",
                "rules": [
                    {
                        "host": networking["host"],
                        "http": {
                            "paths": [
                                {
                                    "path": "/",
                                    "pathType": "Prefix",
                                    "backend": {
                                        "service": {
                                            "name": name,
                                            "port": {"number": runtime["port"]},
                                        }
                                    },
                                }
                            ]
                        },
                    }
                ],
            },
        }
        write_yaml(workload_dir / "ingress.yaml", ingress)
        resources_list.append("ingress.yaml")

    sealed_secret_files = sorted(
        path.name
        for path in workload_dir.glob("*.sealedsecret.yaml")
        if path.is_file() and not path.is_symlink()
    )
    resources_list.extend(sealed_secret_files)
    write_yaml(workload_dir / "kustomization.yaml", {"apiVersion": "kustomize.config.k8s.io/v1beta1", "kind": "Kustomization", "resources": resources_list})

    application = {
        "apiVersion": "argoproj.io/v1alpha1",
        "kind": "Application",
        "metadata": {
            "name": name,
            "namespace": "argocd",
            "finalizers": ["resources-finalizer.argocd.argoproj.io"],
            "annotations": {
                "platform.forge.dev/source-repository": spec["source"]["repository"],
                "platform.forge.dev/source-commit": args.source_commit,
                "platform.forge.dev/image": f"{image}@{args.digest}",
                "platform.forge.dev/contract-version": contract["apiVersion"],
                "platform.forge.dev/workflow": args.workflow_url,
            },
        },
        "spec": {
            "project": "forge-apps",
            "source": {
                "repoURL": args.gitops_repository,
                "targetRevision": "main",
                "path": f"infrastructure/gitops/workloads/{name}",
            },
            "destination": {
                "server": "https://kubernetes.default.svc",
                "namespace": namespace,
            },
            "syncPolicy": {
                "automated": {"prune": True, "selfHeal": True},
            },
        },
    }
    write_yaml(registry_dir / f"{name}.yaml", application)

    dns_plan = {
        "application": name,
        "hostname": networking.get("host") if networking["enabled"] else None,
        "exposure": networking["exposure"],
        "provisioning": {
            "internal": networking["enabled"],
            "public": networking["enabled"] and networking["exposure"] == "external",
        },
        "sourceCommit": args.source_commit,
        "imageDigest": args.digest,
    }
    dns_path = Path(args.gitops_root) / "infrastructure/gitops/dns" / f"{name}.json"
    dns_path.parent.mkdir(parents=True, exist_ok=True)
    dns_path.write_text(json.dumps(dns_plan, indent=2) + "\n", encoding="utf-8", newline="\n")

    print(f"Generated GitOps resources for '{name}' in namespace '{namespace}'.")
    print("DNS desired-state record written; provider reconciliation is separate.")


def build_parser():
    parser = argparse.ArgumentParser(description="Validate and generate Forge application onboarding resources.")
    commands = parser.add_subparsers(dest="command", required=True)

    validate = commands.add_parser("validate")
    validate.add_argument("--contract", required=True)
    validate.add_argument("--schema", required=True)
    validate.add_argument("--expected-repository")
    validate.add_argument("--github-output")
    validate.set_defaults(handler=validate_command)

    generate = commands.add_parser("generate")
    generate.add_argument("--contract", required=True)
    generate.add_argument("--schema", required=True)
    generate.add_argument("--gitops-root", required=True)
    generate.add_argument("--source-repository", required=True)
    generate.add_argument("--source-commit", required=True)
    generate.add_argument("--image", required=True)
    generate.add_argument("--digest", required=True)
    generate.add_argument("--workflow-url", required=True)
    generate.add_argument("--gitops-repository", required=True)
    generate.set_defaults(handler=generate_command)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        args.handler(args)
    except (OSError, ValueError, jsonschema.SchemaError) as error:
        print(f"Onboarding failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
