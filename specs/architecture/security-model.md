# Forge IDP — Security Model

## 1. Security Principles

- Least privilege.
- Secure by default.
- Defense in depth.
- Secret isolation.
- Auditable changes.
- Controlled external exposure.

## 2. Identity and Access

Keycloak is a candidate identity provider for centralized authentication.

Kubernetes access must use RBAC.

Administrative services must require authentication and authorization.

## 3. Secrets Management

Plaintext Secrets must not be committed to Git. GitOps-delivered Kubernetes
credentials use Sealed Secrets, encrypted for the target cluster and scoped to
their destination namespace and name.

Cloudflare API tokens, tunnel credentials, registry credentials, and
certificate private keys must be protected. The Sealed Secrets controller's
private key must be backed up outside Git and restored before encrypted
Secrets are reconciled on a replacement cluster.

## 4. Container Security

- Scan images with Trivy before publication and block HIGH and CRITICAL
  findings.
- Prefer trusted base images.
- Pin image versions.
- Avoid privileged containers unless explicitly justified.
- Enforce non-root containers, disabled privilege escalation, dropped
  capabilities, RuntimeDefault seccomp, digest-pinned images, and no host
  namespaces for onboarded applications.

## 5. Kubernetes Security

- Apply RBAC with least privilege.
- Use namespace isolation.
- Enforce resource requests and limits.
- Apply admission policies.
- Restrict unnecessary network access.
- Avoid privileged workloads.

## 6. Supply Chain Security

- Validate source changes.
- Scan image operating-system and library packages before publication.
- Publish SBOM and provenance attestations with application images.
- Preserve immutable image digests from build through GitOps deployment.
- Prefer immutable image references.
- Restrict GitHub Actions permissions.

## 7. External Exposure

Only explicitly authorized applications may be externally accessible.

Administrative endpoints must receive stronger access controls.

Internal-only applications must not receive public DNS or tunnel routes.

## 8. Auditability

Infrastructure, application, and policy changes must be version-controlled and reviewable.