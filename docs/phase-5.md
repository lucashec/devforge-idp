# Phase 5 — Application Onboarding

## Application contract

Applications add an `app.yaml` file matching
[the JSON Schema](../specs/contracts/application.schema.json). A minimal
example:

```yaml
apiVersion: platform.lab/v1
kind: Application
metadata:
  name: demo-app
  owner: team-platform
spec:
  source:
    repository: https://github.com/acme/demo-app
    branch: main
  runtime:
    type: container
    port: 8080
  build:
    dockerfile: Dockerfile
    context: .
  deployment:
    namespace: forge-app-demo-app
    replicas: 1
    strategy: rolling
  networking:
    enabled: true
    exposure: internal
    host: demo-app.devforge-idp.com
```

The contract's source URL must match the repository running the workflow.
Namespace is deterministic: `forge-app-<metadata.name>`. Hostnames must be
lowercase DNS names. If ingress is disabled, the host is not used.

## Validate locally

Install the pinned Python dependencies and validate the contract:

```sh
python -m pip install -r requirements-onboarding.txt
python scripts/onboard_application.py validate \
  --contract app.yaml \
  --schema specs/contracts/application.schema.json \
  --expected-repository https://github.com/acme/demo-app
```

PowerShell:

```powershell
python -m pip install -r requirements-onboarding.txt
python scripts/onboard_application.py validate `
  --contract app.yaml `
  --schema specs/contracts/application.schema.json `
  --expected-repository https://github.com/acme/demo-app
```

## Enable the reusable workflow

Copy [the onboarding workflow template](../specs/templates/application-onboarding.yml)
into the application repository's `.github/workflows/` directory. Set
`application_name` through `app.yaml` and the `gitops_repository` input to the
platform GitOps repository.

Create a fine-grained GitHub token available to the application workflow with
access to the GitOps repository and only the permissions needed to write
contents and create pull requests. Save it as the application repository
Actions secret `FORGE_GITOPS_TOKEN`. The reusable workflow passes it as
`GITOPS_TOKEN`; it is not written to Git or printed in logs. Prefer a GitHub App
installation token when that integration is established.

Allow the GitHub Actions workflow to publish packages for the application
repository in GHCR. Private GHCR images need a pull secret in the app
namespace. Use Phase 7 Sealed Secrets to create an encrypted `SealedSecret`,
and set `spec.deployment.imagePullSecretName` in `app.yaml`. The onboarding
workflow attaches that secret name to the Deployment but never generates or
stores registry credentials.

## Workflow result

- Pull requests validate the application contract and build inputs without
  publishing or creating GitOps changes.
- Pushes to the configured default branch build and publish a commit-tagged
  GHCR image.
- Automation creates or updates an `onboarding/<app-name>` branch and opens a
  GitOps pull request containing generated resources, image digest, source
  commit, workflow reference, and exposure details.
- Review and merge the GitOps pull request. Argo CD then reconciles the app.
- The generator writes `infrastructure/gitops/dns/<app-name>.json` with DNS
  desired state. DNS providers are not modified by the current workflow; this
  avoids provisioning public DNS before the reviewed change is merged.

## Generated resources

The GitOps pull request contains:

- Namespace `forge-app-<name>`.
- Digest-pinned Deployment with security context and optional health probes.
- ClusterIP Service.
- Optional Traefik Ingress with internal/external exposure metadata.
- Argo CD Application with automated sync after merge.
- DNS desired-state JSON for internal/public exposure policy review.

## Validation

```sh
python scripts/validate_phase5.py
python -m unittest discover -s tests
```

PowerShell:

```powershell
python scripts/validate_phase5.py
python -m unittest discover -s tests
```

