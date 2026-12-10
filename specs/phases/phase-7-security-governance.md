# Phase 7 — Security and Governance

## Goal

Enforce baseline security controls across secret delivery, image publication,
Kubernetes admission, and GitOps-managed application workloads.

## Architecture and ownership

- Argo CD owns the Sealed Secrets controller, Kyverno, and Kyverno policies.
- Controller charts and Git-managed cluster policies use separate, restricted
  AppProjects so Git-hosted policy content cannot create arbitrary cluster
  resources.
- Sealed Secrets encrypts Kubernetes Secret manifests for the target cluster.
  Only encrypted `SealedSecret` resources may be committed; the controller's
  private sealing key must be backed up outside Git.
- The observability dashboard and alert Application uses a restricted
  AppProject that allows SealedSecrets but denies plaintext Secret manifests.
- Onboarded workloads may reference a namespace-scoped SealedSecret as an
  image-pull credential. General runtime environment/volume secret injection
  is not part of this phase.
- Trivy scans locally built application images for HIGH and CRITICAL
  vulnerabilities before publication. Publication also emits an SBOM and
  BuildKit provenance attestations.
- Kyverno uses the stable `policies.kyverno.io/v1` `ValidatingPolicy` API to
  enforce image digests and pod security settings in generated `forge-app-*`
  namespaces.
- Application namespaces and resource kinds remain constrained by the
  `forge-apps` Argo CD AppProject. Its application deployer Role is
  namespace-scoped and must not gain Secret access.

## Enforced workload baseline

For pods created or updated in `forge-app-*` namespaces:

- Every container image must use a SHA-256 digest.
- Containers must run as non-root, disable privilege escalation, and drop all
  Linux capabilities.
- Pods must use the `RuntimeDefault` seccomp profile.
- Host network, PID, and IPC namespaces are not permitted.

These controls align with the onboarding generator. The application contract
cannot opt out of `runAsNonRoot`; resource requests and limits remain an
application contract responsibility.

## Acceptance criteria

- Argo CD reconciles pinned Sealed Secrets and Kyverno releases from the
  dedicated `forge-security` AppProject.
- The Sealed Secrets controller runs in `forge-security`; SealedSecrets are
  namespace- and name-scoped and materialize their Kubernetes Secret only in
  the target namespace.
- The Grafana administrator credential is delivered as an encrypted
  `SealedSecret`; no plaintext Secret or credential is stored in Git.
- An application can use an encrypted, namespace-scoped registry pull Secret
  referenced through `deployment.imagePullSecretName`.
- The Sealed Secrets private key has a documented, verified backup and restore
  procedure outside the repository.
- Application CI scans the locally built image and blocks publication on
  HIGH or CRITICAL vulnerabilities. The exact scanned image is published with
  SBOM and provenance attestations and retains its immutable digest output.
- Kyverno denies generated application pods that violate the enforced
  workload baseline.
- Existing RBAC and the `forge-apps` AppProject do not grant application
  deployers Secret access or cluster-scoped permissions.
- Static Phase 7 validation checks the manifests, policy scope, workflow
  ordering, and required documentation.

Phase 7 remains In Progress until these controls are reconciled and their
runtime behavior, key recovery, and CI scan gate are verified on K3d.
