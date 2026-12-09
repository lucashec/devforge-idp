$ErrorActionPreference = "Stop"

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$k3sImage = if ($env:K3S_IMAGE) { $env:K3S_IMAGE } else { "rancher/k3s:v1.37.3-k3s1" }
$traefikChartVersion = if ($env:TRAEFIK_CHART_VERSION) { $env:TRAEFIK_CHART_VERSION } else { "43.1.0" }

function Invoke-Native {
    param(
        [Parameter(Mandatory = $true)][string]$Command,
        [Parameter(Mandatory = $true)][string[]]$Arguments
    )

    & $Command @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$Command exited with code $LASTEXITCODE"
    }
}

foreach ($command in @("docker", "k3d", "kubectl", "helm")) {
    if (-not (Get-Command $command -ErrorAction SilentlyContinue)) {
        throw "Required command not found: $command"
    }
}

if ($k3sImage -notmatch "^rancher/k3s:.+") {
    throw "K3S_IMAGE must be an explicit rancher/k3s:<version> image."
}

Invoke-Native "docker" @("info")
Invoke-Native "docker" @("network", "inspect", "forge-admin")

$clusterJson = & k3d cluster list -o json
if ($LASTEXITCODE -ne 0) {
    throw "k3d cluster list failed with code $LASTEXITCODE"
}
$clusters = @($clusterJson | ConvertFrom-Json)
if ($clusters.name -notcontains "forge") {
    Invoke-Native "k3d" @(
        "cluster", "create",
        "--config", (Join-Path $repoRoot "infrastructure\kubernetes\k3d\config.yaml"),
        "--image", $k3sImage,
        "--wait"
    )
}

Invoke-Native "kubectl" @("config", "use-context", "k3d-forge")
Invoke-Native "kubectl" @("wait", "--for=condition=Ready", "nodes", "--all", "--timeout=180s")
Invoke-Native "kubectl" @(
    "apply", "-f",
    (Join-Path $repoRoot "infrastructure\kubernetes\manifests\namespaces-rbac.yaml")
)

Invoke-Native "helm" @("repo", "add", "traefik", "https://traefik.github.io/charts", "--force-update")
Invoke-Native "helm" @("repo", "update", "traefik")
Invoke-Native "helm" @(
    "upgrade", "--install", "traefik", "traefik/traefik",
    "--version", $traefikChartVersion,
    "--namespace", "traefik",
    "--values", (Join-Path $repoRoot "infrastructure\kubernetes\traefik\values.yaml"),
    "--wait",
    "--timeout", "5m"
)

Invoke-Native "kubectl" @("wait", "--for=condition=Ready", "pods", "--all", "--namespace", "traefik", "--timeout=180s")
Invoke-Native "kubectl" @("get", "storageclass", "local-path")

Write-Output "K3d cluster and Traefik bootstrap completed."
