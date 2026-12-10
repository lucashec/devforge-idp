# Phase 7 — Security and Governance Runbook

## Prerequisites

- Use the `k3d-forge` Kubernetes context.
- Argo CD is installed and the `forge-gitops` root Application is Synced.
- The Phase 7 registry Applications have been merged to the GitOps branch.

```bash
kubectl config current-context
kubectl get applications -n argocd
```

The security AppProject, Sealed Secrets controller, Kyverno, and policies are
installed by Argo CD. Do not install their Helm charts manually.

## Reconcile Phase 7

The Applications auto-sync after the registry changes are merged. To request an
immediate refresh with the Argo CD CLI:

```bash
argocd app sync forge-gitops
argocd app sync forge-security-sealed-secrets
argocd app sync forge-security-kyverno
argocd app sync forge-security-policies
```

Check controller and policy readiness:

```bash
kubectl get applications -n argocd
kubectl get pods -n forge-security
kubectl get pods -n kyverno
kubectl get validatingpolicies.policies.kyverno.io
```

## Install `kubeseal` in WSL

The controller chart is pinned at Sealed Secrets `2.22.0` (controller
`0.41.2`). Install the matching Linux client in WSL:

```bash
SEALED_SECRETS_VERSION=0.41.2
curl -fsSLo /tmp/kubeseal.tar.gz \
  "https://github.com/bitnami/sealed-secrets/releases/download/v${SEALED_SECRETS_VERSION}/kubeseal-${SEALED_SECRETS_VERSION}-linux-amd64.tar.gz"
mkdir -p "$HOME/.local/bin"
tar -xzf /tmp/kubeseal.tar.gz -C "$HOME/.local/bin" kubeseal
rm /tmp/kubeseal.tar.gz
export PATH="$HOME/.local/bin:$PATH"
kubeseal --version
```

Add `"$HOME/.local/bin"` to your WSL shell profile if it is not already on
`PATH`.

## Encrypt the Grafana administrator Secret

The Phase 6 Grafana chart expects a Secret named `forge-grafana-admin` in namespace
`observability`. Seal it using the public certificate fetched from the
in-cluster controller. The `strict` scope binds the ciphertext to both the
Secret name and namespace.

```bash
read -r -s -p "Grafana admin password: " GRAFANA_PASSWORD
printf '\n'
kubectl create secret generic forge-grafana-admin \
  --namespace observability \
  --from-literal=admin-user=admin \
  --from-literal=admin-password="$GRAFANA_PASSWORD" \
  --dry-run=client -o yaml |
  kubeseal \
    --controller-name sealed-secrets-controller \
    --controller-namespace forge-security \
    --scope strict \
    --format yaml \
    > infrastructure/gitops/observability/config/forge-grafana-admin-sealedsecret.yaml
unset GRAFANA_PASSWORD
```

Review the generated file: it must contain `kind: SealedSecret` and encrypted
`spec.encryptedData`, not a plaintext Kubernetes `Secret`. Commit and push only
that encrypted manifest. Argo CD applies it from the observability config
directory, and the controller creates the `forge-grafana-admin` Secret in
`observability`.

If a plaintext `grafana-admin` Secret was created during Phase 6 bootstrap,
keep it until Grafana is healthy using the sealed `forge-grafana-admin`
credential, then remove the obsolete plaintext Secret:

```bash
kubectl get sealedsecret forge-grafana-admin -n observability
kubectl get secret forge-grafana-admin -n observability
kubectl delete secret grafana-admin -n observability
```

Do not put password values, generated plaintext Secret YAML, or private
sealing keys in Git.

## Seal an application registry pull Secret

For private GHCR images, create the encrypted Secret in the workload namespace
before onboarding. The GitOps file must be committed before running onboarding
so the generator includes matching `*.sealedsecret.yaml` files in its
Kustomization. Set `spec.deployment.imagePullSecretName` to the Secret name in
the application's `app.yaml`.

```bash
APP_NAME=demo-app
APP_NAMESPACE="forge-app-${APP_NAME}"
SECRET_NAME=ghcr-pull
read -r -p "GHCR username: " GHCR_USERNAME
read -r -s -p "GHCR read token: " GHCR_TOKEN
printf '\n'
mkdir -p "infrastructure/gitops/workloads/${APP_NAME}"
kubectl create secret docker-registry "$SECRET_NAME" \
  --namespace "$APP_NAMESPACE" \
  --docker-server=ghcr.io \
  --docker-username="$GHCR_USERNAME" \
  --docker-password="$GHCR_TOKEN" \
  --dry-run=client -o yaml |
  kubeseal \
    --controller-name sealed-secrets-controller \
    --controller-namespace forge-security \
    --scope strict \
    --format yaml \
    > "infrastructure/gitops/workloads/${APP_NAME}/${SECRET_NAME}.sealedsecret.yaml"
unset GHCR_USERNAME GHCR_TOKEN
```

Commit only the sealed manifest. The registry token must have package-read
access only. Runtime application credentials are not yet injected by the
onboarding contract.

## Back up and restore the sealing key

Sealed Secrets cannot be decrypted after losing the controller's private key.
Back up the key outside the repository and restrict access to the backup:

```bash
umask 077
kubectl get secret -n forge-security \
  -l sealedsecrets.bitnami.com/sealed-secrets-key \
  -o yaml > "$HOME/sealed-secrets-key-backup.yaml"
```

Store that file in an approved encrypted backup location. On a replacement
cluster, create the namespace and restore the key before bootstrapping Argo CD
or reconciling the Sealed Secrets Application. Otherwise the controller may
generate a new key and existing ciphertext will not decrypt:

```bash
kubectl create namespace forge-security
kubectl apply -f "$HOME/sealed-secrets-key-backup.yaml"
```

Keep the original controller namespace and key Secret metadata intact. Verify
that existing SealedSecrets decrypt successfully after recovery.

## Trivy and supply-chain controls

The reusable application CI workflow builds the image locally, scans it with
Trivy, and fails before the publication job if a HIGH or CRITICAL vulnerability
is found. Pull requests run the same scan but do not publish. For successful
pushes, CI transports the exact scanned image and its SBOM to the publication
job, publishes that image, and attaches GitHub provenance and SBOM attestations.
The existing image digest output remains the identifier used by onboarding.

Review vulnerability findings and remediate the source or base image before
re-running CI. Do not add a blanket ignore rule to bypass the scan gate.

## Kyverno policy behavior

The `forge-app-pod-baseline` ValidatingPolicy applies only to Pod admission
requests in namespaces whose names start with `forge-app-`. It denies
non-digest images, root-capable containers, privilege escalation, retained
Linux capabilities, missing `RuntimeDefault` seccomp, and host namespace use.
Generated manifests already satisfy this baseline.

To inspect enforcement after deployment:

```bash
kubectl get validatingpolicies.policies.kyverno.io forge-app-pod-baseline -o yaml
kubectl get events -A --field-selector type=Warning
```

## Validation

Run the Phase 7 static validation and existing repository checks:

```bash
python scripts/validate_phase7.py
python scripts/validate_phase6.py
python -m unittest discover -s tests
```

Static checks do not replace live K3d validation. Phase 7 remains In Progress
until SealedSecret recovery, Kyverno admission denial, and the CI scan gate are
verified.
