# Forge IDP — Functional and Non-Functional Requirements

## 1. Purpose

Define the functional and non-functional requirements of the Forge Internal Developer Platform.

## 2. Functional Requirements

### FR-001 — Infrastructure Provisioning

The platform must provide reproducible infrastructure provisioning using Terraform.

Acceptance criteria:
- Infrastructure configuration must be version-controlled.
- Terraform modules must be reusable.
- Environment-specific values must be configurable.
- Provisioning and destruction operations must be documented.
- Secrets must not be stored in Terraform source files.

### FR-002 — Configuration Management

The platform must use Ansible for configuration management.

Acceptance criteria:
- Playbooks must be idempotent whenever possible.
- Roles must be reusable.
- Inventories must support environment separation.
- Kubernetes bootstrap resources must be configurable through Ansible.

### FR-003 — Container Platform

The platform must support Docker-based infrastructure and a local Kubernetes environment using K3d.

Acceptance criteria:
- Platform services must have reproducible configurations.
- Kubernetes clusters must be created and configured automatically.
- Persistent data must use explicitly configured storage.

### FR-004 — Domain and DNS Management

The platform must use a real registered domain.

Acceptance criteria:
- Namecheap is the selected domain registrar.
- Cloudflare is the selected public DNS provider.
- Technitium is the selected internal DNS provider.
- Domain names must be configurable.
- Internal and external DNS resolution must be supported.
- Application DNS records must be generated or managed automatically.
- DNS credentials must be protected.

### FR-005 — Application Ingress

The platform must use Traefik as its reverse proxy and Kubernetes ingress controller.

Acceptance criteria:
- Applications must be accessible through configured hostnames.
- HTTP-to-HTTPS redirection must be supported.
- Routing must be generated from application configuration.
- Administrative endpoints must have access controls.

### FR-006 — External Connectivity

The platform must support controlled external access through Cloudflare Tunnel.

Acceptance criteria:
- External connectivity must not require inbound router port forwarding.
- Only explicitly authorized hostnames must be exposed.
- Internal-only applications must not be publicly accessible.
- Tunnel credentials must be protected.

### FR-007 — Continuous Integration

The platform must use GitHub Actions for application CI workflows.

Acceptance criteria:
- Changes to application repositories must trigger validation.
- Container images must be built automatically.
- Images must be published to GHCR.
- Image tags must be traceable to source revisions.
- Failed validations must prevent publication.

### FR-008 — GitOps Deployment

The platform must use ArgoCD to reconcile desired Kubernetes state from Git repositories.

Acceptance criteria:
- Git must be the source of truth for managed application resources.
- ArgoCD must detect configuration changes.
- Deployment status must be observable.
- Resource ownership must not conflict with Ansible.

### FR-009 — Automated Application Onboarding

The platform must support application registration through a declarative `app.yaml` contract.

Acceptance criteria:
- Application configuration must be validated against JSON Schema.
- Application namespaces must be configured automatically.
- Deployment resources must be generated from approved templates.
- Application ingress must be configured automatically.
- GitOps registration must be automated.
- DNS configuration must follow the application exposure policy.
- Onboarding failures must provide actionable feedback.

### FR-010 — Observability

The platform must provide centralized metrics, logs, traces, and dashboards.

Acceptance criteria:
- Platform health must be observable.
- Kubernetes nodes and pods must expose relevant metrics.
- Applications must be able to export telemetry.
- Dashboards must support platform and application views.
- Alerts must be configurable.

### FR-011 — Security and Governance

The platform must incorporate security controls throughout the delivery lifecycle.

Acceptance criteria:
- Container images must be scanned before publication and must include
  traceable SBOM and provenance attestations.
- Kubernetes access must follow RBAC.
- Plaintext Secrets and sealing keys must not be committed to Git; encrypted
  SealedSecrets may be committed for GitOps delivery.
- Encrypted SealedSecrets must provide GitOps-managed secret delivery.
- Admission policies must validate Kubernetes resources.
- Administrative applications must require authentication.
- Deployment artifacts must be traceable.

## 3. Non-Functional Requirements

### NFR-001 — Reproducibility

The platform must be deployable repeatedly using documented automation.

### NFR-002 — Modularity

Infrastructure, networking, Kubernetes, GitOps, observability, and security must have clearly separated responsibilities.

### NFR-003 — Maintainability

Configurations must be readable, documented, and reusable.

### NFR-004 — Security

Credentials must be protected, permissions minimized, and external access restricted by default.

### NFR-005 — Observability

Platform components must expose enough telemetry to diagnose operational failures.

### NFR-006 — Portability

Application deployment contracts must avoid unnecessary coupling to a specific application language or framework.

### NFR-007 — Idempotency

Repeated execution of configuration automation must converge to the desired state without unintended changes.

### NFR-008 — Recoverability

The platform must document backup and recovery procedures for persistent services and configuration state.

### NFR-009 — Developer Experience

A developer should be able to onboard an application with a minimal set of declarative files and a GitHub push.

### NFR-010 — Cost Awareness

The local platform must prioritize open-source components and avoid unnecessary recurring cloud costs.

## 4. Requirement Traceability

Every requirement must be linked to:
- Its detailed domain specification.
- Its implementation tasks.
- Its automated validation.
- Its acceptance evidence.

| Requirement | Detailed specification | Implementation tasks | Automated validation | Acceptance evidence |
|---|---|---|---|---|
| FR-001 | [Architecture Overview](../architecture/overview.md), [Deployment Model](../architecture/deployment-model.md) | [Roadmap Phase 2](roadmap.md#phase-2--infrastructure-foundation) | Repository Phase 1 file and contract validation | Specification review and successful repository validation |
| FR-002 | [Deployment Model](../architecture/deployment-model.md) | [Roadmap Phase 2](roadmap.md#phase-2--infrastructure-foundation) | Repository Phase 1 file and contract validation | Specification review and reusable automation ownership documented |
| FR-003 | [Architecture Overview](../architecture/overview.md), [ADR-001](../architecture/architecture-decision-records/ADR-001-container-orchestration.md), [Phase 3 Specification](../phases/phase-3-kubernetes-platform.md) | [Roadmap Phases 2-3](roadmap.md#phase-3--kubernetes-platform) | Phase 2 and Phase 3 repository validators | Docker/K3d decision and cluster bootstrap validation |
| FR-004 | [Network Topology](../architecture/network-topology.md), [DNS Architecture](../domains/dns-networking/dns-architecture.md), [Domain Management](../domains/dns-networking/domain-management.md) | [Roadmap Phase 2](roadmap.md#phase-2--infrastructure-foundation) | Repository Phase 1 file and contract validation | DNS strategy and domain model reviewed |
| FR-005 | [Network Topology](../architecture/network-topology.md), [Phase 3 Specification](../phases/phase-3-kubernetes-platform.md) | [Roadmap Phase 3](roadmap.md#phase-3--kubernetes-platform) | Phase 3 repository validator and Traefik bootstrap health check | Traefik ingress architecture and runtime readiness validated |
| FR-006 | [Network Topology](../architecture/network-topology.md), [Deployment Model](../architecture/deployment-model.md) | [Roadmap Phase 2](roadmap.md#phase-2--infrastructure-foundation) | Repository Phase 1 file and contract validation | Controlled external access model reviewed |
| FR-007 | [Deployment Model](../architecture/deployment-model.md), [Architecture Overview](../architecture/overview.md), [Phase 4 Specification](../phases/phase-4-cicd-gitops.md) | [Roadmap Phase 4](roadmap.md#phase-4--cicd-and-gitops) | Phase 4 validator and application workflow checks | GHCR publication is restricted to successful non-PR builds and tagged by source revision |
| FR-008 | [Architecture Overview](../architecture/overview.md), [Deployment Model](../architecture/deployment-model.md), [Pull Request Policy](../domains/gitops/pull-request-policy.md), [Phase 4 Specification](../phases/phase-4-cicd-gitops.md) | [Roadmap Phase 4](roadmap.md#phase-4--cicd-and-gitops) | Phase 4 validator and Argo CD bootstrap health check | Argo CD project enforces repository, namespace, and resource boundaries |
| FR-009 | [Application Contract](../contracts/application.schema.json), [Phase 5 Specification](../phases/phase-5-automated-onboarding.md), [Deployment Model](../architecture/deployment-model.md) | [Roadmap Phase 5](roadmap.md#phase-5--automated-application-onboarding) | Phase 5 validator and focused contract/generator tests | Contract validation and deterministic, review-gated GitOps generation; provider DNS reconciliation remains pending |
| FR-010 | [Architecture Overview](../architecture/overview.md), [Security Model](../architecture/security-model.md), [Phase 6 Specification](../phases/phase-6-observability.md) | [Roadmap Phase 6](roadmap.md#phase-6--observability) | Phase 6 validator and live K3d acceptance | Metrics, logs, and traces are queryable; dashboards and alert rules are active |
| FR-011 | [Security Model](../architecture/security-model.md), [Deployment Model](../architecture/deployment-model.md), [Phase 7 Specification](../phases/phase-7-security-governance.md) | [Roadmap Phase 7](roadmap.md#phase-7--security-and-governance) | Phase 7 validator and repository validation workflow | Trivy gate, Sealed Secrets recovery, Kyverno admission policy, least-privilege RBAC, and image provenance verified |
| NFR-001 | [Deployment Model](../architecture/deployment-model.md) | [Roadmap Phases 2-8](roadmap.md) | Repository validation workflow | Automation and rollback models documented |
| NFR-002 | [Architecture Overview](../architecture/overview.md) | [Roadmap Phases 2-8](roadmap.md) | Repository structure validation | Logical planes and ownership boundaries documented |
| NFR-003 | [Project Constitution](../constitution.md), [Architecture Overview](../architecture/overview.md) | [Roadmap Phases 2-8](roadmap.md) | Markdown and JSON repository validation | Reusable and documented specification structure present |
| NFR-004 | [Security Model](../architecture/security-model.md), [Network Topology](../architecture/network-topology.md), [Phase 7 Specification](../phases/phase-7-security-governance.md) | [Roadmap Phase 7](roadmap.md#phase-7--security-and-governance) | Phase 7 validator and repository validation workflow | Least-privilege, admission policy, and secret-handling controls validated |
| NFR-005 | [Architecture Overview](../architecture/overview.md), [Phase 6 Specification](../phases/phase-6-observability.md) | [Roadmap Phase 6](roadmap.md#phase-6--observability) | Phase 6 validator and live K3d acceptance | Internal-only observability services, bounded retention, and externalized credentials |
| NFR-006 | [Application Contract](../contracts/application.schema.json) | [Roadmap Phase 5](roadmap.md#phase-5--automated-application-onboarding) | JSON Schema parsing and required contract fields validation | Contract is language-neutral and declarative |
| NFR-007 | [Deployment Model](../architecture/deployment-model.md), [Pull Request Policy](../domains/gitops/pull-request-policy.md) | [Roadmap Phases 2-5](roadmap.md) | Repository validation workflow | Idempotent ownership and reconciliation model documented |
| NFR-008 | [Deployment Model](../architecture/deployment-model.md), [Phase 8 Specification](../phases/phase-8-end-to-end-validation.md) | [Roadmap Phase 8](roadmap.md#phase-8--end-to-end-validation) | Phase 8 recovery drill and evidence review | Sealed Secrets key and representative persistent data are restored and verified in a disposable cluster |
| NFR-009 | [Developer User Journeys](user-journeys.md), [Application Contract](../contracts/application.schema.json), [Phase 5 Specification](../phases/phase-5-automated-onboarding.md) | [Roadmap Phase 5](roadmap.md#phase-5--automated-application-onboarding) | Phase 5 validator and onboarding workflow checks | Declarative contract produces reviewable GitOps changes; DNS provider automation remains pending |
| NFR-010 | [Architecture Overview](../architecture/overview.md), [ADR-001](../architecture/architecture-decision-records/ADR-001-container-orchestration.md) | [Roadmap Phases 2-8](roadmap.md) | Repository validation workflow | Open-source local-platform decisions accepted |

## 5. Scope

The first implementation targets a local Home Lab running on Docker and K3d.

The architecture must allow future evolution without requiring a complete redesign for a cloud Kubernetes environment.