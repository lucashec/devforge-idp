import json
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "infrastructure/gitops/registry"
APPLICATIONS = REGISTRY / "applications"


def require(condition, message):
    if not condition:
        raise SystemExit(f"Phase 6 validation failed: {message}")


required_files = (
    "specs/phases/phase-6-observability.md",
    "docs/phase-6.md",
    "infrastructure/gitops/registry/projects/forge-observability.yaml",
    "infrastructure/gitops/registry/projects/forge-observability-config.yaml",
    "infrastructure/gitops/observability/config/platform-overview-dashboard.yaml",
    "infrastructure/gitops/observability/config/collector-alerts.yaml",
)
for relative_path in required_files:
    require((ROOT / relative_path).is_file(), f"missing {relative_path}")

project = yaml.safe_load(
    (REGISTRY / "projects/forge-observability.yaml").read_text(encoding="utf-8")
)
require(project["kind"] == "AppProject", "observability project is not an AppProject")
require(project["metadata"]["name"] == "forge-observability", "wrong project name")
require(
    project["spec"]["destinations"] == [
        {"server": "https://kubernetes.default.svc", "namespace": "observability"}
    ],
    "observability project must be limited to its namespace",
)
cluster_resources = {
    (resource["group"], resource["kind"])
    for resource in project["spec"]["clusterResourceWhitelist"]
}
require(
    {
        ("apiextensions.k8s.io", "CustomResourceDefinition"),
        ("rbac.authorization.k8s.io", "ClusterRole"),
        ("rbac.authorization.k8s.io", "ClusterRoleBinding"),
    }.issubset(cluster_resources),
    "project must allow the Prometheus Operator CRDs and cluster RBAC",
)

expected_apps = {
    "forge-observability-prometheus.yaml": (
        "https://prometheus-community.github.io/helm-charts",
        "kube-prometheus-stack",
        "95.0.0",
    ),
    "forge-observability-loki.yaml": (
        "https://grafana.github.io/helm-charts",
        "loki",
        "7.7.0",
    ),
    "forge-observability-tempo.yaml": (
        "https://grafana.github.io/helm-charts",
        "tempo",
        "1.24.4",
    ),
    "forge-observability-collector.yaml": (
        "https://open-telemetry.github.io/opentelemetry-helm-charts",
        "opentelemetry-collector",
        "0.184.3",
    ),
}

for filename, expected in expected_apps.items():
    app = yaml.safe_load((APPLICATIONS / filename).read_text(encoding="utf-8"))
    require(app["kind"] == "Application", f"{filename} is not an Application")
    require(app["spec"]["project"] == "forge-observability", f"{filename} uses the wrong project")
    source = app["spec"]["source"]
    require(
        source["repoURL"] in project["spec"]["sourceRepos"],
        f"{filename} source repository is not allowed by its AppProject",
    )
    require(
        (source.get("repoURL"), source.get("chart"), source.get("targetRevision")) == expected,
        f"{filename} must use its pinned Helm chart version",
    )
    require(
        app["spec"]["destination"]["namespace"] == "observability",
        f"{filename} must deploy only to observability",
    )
    require(
        "CreateNamespace=true" in app["spec"]["syncPolicy"]["syncOptions"],
        f"{filename} must create the observability namespace",
    )
    helm_values = yaml.safe_load(source["helm"]["values"])
    if filename == "forge-observability-prometheus.yaml":
        for component in (
            "coreDns",
            "kubeControllerManager",
            "kubeEtcd",
            "kubeProxy",
            "kubeScheduler",
        ):
            require(
                helm_values[component]["enabled"] is False,
                f"{component} must be disabled to keep chart resources in observability",
            )
        require(
            helm_values["grafana"]["admin"]["existingSecret"] == "forge-grafana-admin",
            "Grafana credentials must come from the Sealed Secrets-managed Secret",
        )
        require(
            helm_values["grafana"]["ingress"]["enabled"] is False,
            "Grafana must not be exposed through an ingress",
        )
        require(
            helm_values["grafana"]["sidecar"]["dashboards"]["label"]
            == "grafana_dashboard",
            "Grafana dashboard sidecar must watch the dashboard ConfigMap label",
        )
        require(
            {source["uid"] for source in helm_values["grafana"]["additionalDataSources"]}
            == {"loki", "tempo"},
            "Grafana must provision Loki and Tempo data sources",
        )
        require(
            helm_values["prometheus"]["prometheusSpec"]["enableRemoteWriteReceiver"],
            "Prometheus must accept Collector remote-write metrics",
        )
        require(
            helm_values["prometheus"]["prometheusSpec"]["retention"] == "7d",
            "Prometheus retention must be seven days",
        )
        require(
            "ServerSideApply=true" in app["spec"]["syncPolicy"]["syncOptions"],
            "Prometheus Operator CRDs must sync with server-side apply",
        )
    elif filename == "forge-observability-loki.yaml":
        require(
            helm_values["deploymentMode"] == "SingleBinary",
            "Loki must use the single-binary local deployment mode",
        )
        require(
            helm_values["loki"]["limits_config"]["retention_period"] == "168h",
            "Loki retention must be seven days",
        )
    elif filename == "forge-observability-tempo.yaml":
        require(helm_values["retention"] == "168h", "Tempo retention must be seven days")
    elif filename == "forge-observability-collector.yaml":
        config = helm_values["config"]
        pipelines = config["service"]["pipelines"]
        require(
            set(pipelines) == {"logs", "metrics", "traces"},
            "Collector must route all OTLP signals",
        )
        require(
            "otlphttp/loki" in pipelines["logs"]["exporters"],
            "Collector logs must be sent to Loki",
        )
        require(
            "prometheusremotewrite" in pipelines["metrics"]["exporters"],
            "Collector metrics must be sent to Prometheus",
        )
        require(
            "otlp/tempo" in pipelines["traces"]["exporters"],
            "Collector traces must be sent to Tempo",
        )
        require(
            helm_values["mode"] == "deployment",
            "Collector must run as a deployment, not a node-bound agent",
        )

config_application = yaml.safe_load(
    (APPLICATIONS / "forge-observability-config.yaml").read_text(encoding="utf-8")
)
config_project = yaml.safe_load(
    (REGISTRY / "projects/forge-observability-config.yaml").read_text(encoding="utf-8")
)
require(
    config_application["spec"]["project"] == "forge-observability-config",
    "config Application must use the restricted observability config project",
)
require(
    config_application["spec"]["source"]["path"]
    == "infrastructure/gitops/observability/config",
    "config Application must point to the observability configuration",
)
require(
    config_application["spec"]["source"]["repoURL"]
    in config_project["spec"]["sourceRepos"],
    "config Application source repository is not allowed by its project",
)
require(
    config_project["spec"]["namespaceResourceWhitelist"]
    == [
        {"group": "", "kind": "ConfigMap"},
        {"group": "bitnami.com", "kind": "SealedSecret"},
        {"group": "monitoring.coreos.com", "kind": "PrometheusRule"},
    ],
    "observability config project must allow only dashboards, alerts, and SealedSecrets",
)
require(
    all(
        not (
            resource.get("group") == ""
            and resource.get("kind") == "Secret"
        )
        for resource in config_project["spec"]["namespaceResourceWhitelist"]
    ),
    "observability config project must not permit plaintext Secrets",
)
require(
    config_application["spec"]["syncPolicy"]["retry"]["limit"] > 0,
    "config Application must retry while Prometheus Operator CRDs are installing",
)

dashboard = yaml.safe_load(
    (
        ROOT
        / "infrastructure/gitops/observability/config/platform-overview-dashboard.yaml"
    ).read_text(encoding="utf-8")
)
dashboard_json = json.loads(dashboard["data"]["forge-platform-overview.json"])
require(dashboard_json["uid"] == "forge-platform-overview", "dashboard UID is incorrect")
require(dashboard["metadata"]["labels"].get("grafana_dashboard") == "1",
        "Grafana dashboard sidecar label is missing")

alerts = yaml.safe_load(
    (ROOT / "infrastructure/gitops/observability/config/collector-alerts.yaml").read_text(
        encoding="utf-8"
    )
)
alert_rules = alerts["spec"]["groups"][0]["rules"]
require(len(alert_rules) == 3, "Collector must have alerts for all three telemetry signals")
require(
    {rule["alert"] for rule in alert_rules}
    == {
        "ForgeCollectorSpanExportFailures",
        "ForgeCollectorLogExportFailures",
        "ForgeCollectorMetricExportFailures",
    },
    "Collector alert set is incomplete",
)

print("Repository Phase 6 validation OK")
