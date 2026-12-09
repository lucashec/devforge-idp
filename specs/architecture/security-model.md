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

Secrets must not be committed to Git.

The platform must support a dedicated secrets management solution.

Cloudflare API tokens, tunnel credentials, registry credentials, and certificate private keys must be protected.

## 4. Container Security

- Scan images before publication.
- Prefer trusted base images.
- Pin image versions.
- Avoid privileged containers unless explicitly justified.
- Use non-root containers whenever possible.

## 5. Kubernetes Security

- Apply RBAC with least privilege.
- Use namespace isolation.
- Enforce resource requests and limits.
- Apply admission policies.
- Restrict unnecessary network access.
- Avoid privileged workloads.

## 6. Supply Chain Security

- Validate source changes.
- Scan dependencies and images.
- Preserve image provenance.
- Prefer immutable image references.
- Restrict GitHub Actions permissions.

## 7. External Exposure

Only explicitly authorized applications may be externally accessible.

Administrative endpoints must receive stronger access controls.

Internal-only applications must not receive public DNS or tunnel routes.

## 8. Auditability

Infrastructure, application, and policy changes must be version-controlled and reviewable.