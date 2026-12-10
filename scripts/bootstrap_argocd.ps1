$ErrorActionPreference = "Stop"

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$argoChartVersion = if ($env:ARGOCD_CHART_VERSION) { $env:ARGOCD_CHART_VERSION } else { "10.20.9" }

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

foreach ($command in @("kubectl", "helm")) {
    if (-not (Get-Command $command -ErrorAction SilentlyContinue)) {
        throw "Required command not found: $command"
    }
}

$context = & kubectl config current-context
if ($LASTEXITCODE -ne 0) {
    throw "Unable to determine the active Kubernetes context."
}
if ($context -ne "k3d-forge") {
    throw "Refusing to install Argo CD into context '$context'; expected 'k3d-forge'."
}

Invoke-Native "kubectl" @("get", "nodes")
Invoke-Native "helm" @("repo", "add", "argo", "https://argoproj.github.io/argo-helm", "--force-update")
Invoke-Native "helm" @("repo", "update", "argo")
Invoke-Native "helm" @(
    "upgrade", "--install", "argocd", "argo/argo-cd",
    "--version", $argoChartVersion,
    "--namespace", "argocd",
    "--create-namespace",
    "--wait",
    "--timeout", "10m"
)

Invoke-Native "kubectl" @(
    "apply", "-f",
    (Join-Path $repoRoot "infrastructure\gitops\projects\forge-apps.yaml")
)
Invoke-Native "kubectl" @("wait", "--for=condition=Ready", "pods", "--all", "--namespace", "argocd", "--timeout=300s")

Write-Output "Argo CD installed and forge-apps project configured."
