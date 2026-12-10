# Phase 4 — CI/CD and GitOps Runbook

## Application CI and GHCR

The reusable workflow in `.github/workflows/application-ci.yml` validates an
application image name and build paths, then publishes an image to GHCR for
non-pull-request events. It tags images with the source commit SHA and exposes
the published image name and digest as reusable workflow outputs.

Copy [the caller template](../specs/templates/application-ci.yml) into an
application repository's `.github/workflows/` directory. Replace the
`application_name` placeholder and configure the reusable workflow reference
to a reviewed release or commit of this repository. Grant `packages: write` in
the caller workflow for publication. Pull requests validate inputs but do not
publish images.

Each application package must allow GitHub Actions to publish packages:

1. Open the package settings in GitHub.
2. Grant the application repository Actions access to the package.
3. Keep the workflow token permissions limited to `contents: read` and
   `packages: write`.

The workflow builds the caller repository's Dockerfile and does not update
GitOps configuration. GitOps registration and image update automation belong
to Phase 5.

## Argo CD installation

Prerequisites: complete Phase 3 and ensure the current context is `k3d-forge`.
The bootstrap refuses any other context. It installs Argo CD with the pinned
helm chart version `10.20.9`, installs the `forge-root` bootstrap AppProject,
then applies the GitOps root Application. That root Application can only
reconcile AppProjects and child Applications in `argocd`; it reconciles the
restricted `forge-apps` project and application registry.

### macOS and Linux

```sh
bash scripts/bootstrap_argocd.sh
kubectl get pods --namespace argocd
kubectl get appproject forge-apps --namespace argocd
```

### Windows PowerShell

```powershell
.\scripts\bootstrap_argocd.ps1
kubectl get pods --namespace argocd
kubectl get appproject forge-apps --namespace argocd
```

## Access Argo CD locally

Use port forwarding rather than exposing the administrative API through a
public ingress:

```sh
kubectl port-forward svc/argocd-server -n argocd 8080:443
```

```powershell
kubectl port-forward svc/argocd-server -n argocd 8080:443
```

Open `https://localhost:8080`. Retrieve the initial admin password only when
needed:

```sh
kubectl get secret argocd-initial-admin-secret -n argocd \
  -o jsonpath='{.data.password}' | base64 --decode
```

```powershell
$encoded = kubectl get secret argocd-initial-admin-secret -n argocd -o jsonpath="{.data.password}"
[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($encoded))
```

Change the initial password after the first login. Do not commit credentials.

## GitOps structure and validation

The initial repository layout is documented in
[infrastructure/gitops/README.md](../infrastructure/gitops/README.md).
The `forge-apps` AppProject allows the platform Git repository and generated
`forge-app-*` namespaces. Namespace is the only permitted cluster-scoped
resource; approved workload resources are limited by the project policy.
Kubernetes Secrets remain out of GitOps.

Run static repository validation:

```sh
python scripts/validate_phase4.py
```

```powershell
python scripts/validate_phase4.py
```

