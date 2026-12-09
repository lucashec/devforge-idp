# Forge IDP — Project Constitution

## 1. Purpose

Forge IDP is an Internal Developer Platform designed to automate application delivery, infrastructure provisioning, configuration management, GitOps workflows, security governance, and observability.

The platform must prioritize automation, reproducibility, maintainability, and developer experience.

## 2. Core Principles

### 2.1 Specification First

Every significant capability must have a documented specification before implementation.

Specifications are the source of truth for expected behavior, acceptance criteria, and technical constraints.

### 2.2 Infrastructure as Code

Infrastructure and platform configuration must be declarative and version-controlled.

Terraform is the standard for infrastructure provisioning.

Ansible is the standard for configuration management and initial Kubernetes resource configuration.

### 2.3 GitOps

ArgoCD is responsible for reconciling application and platform resources declared in Git.

A resource must have a single authoritative management mechanism. Ansible and ArgoCD must not simultaneously manage the same resource.

### 2.4 Automation by Default

Manual operations must be minimized.

Application onboarding should require only a small set of declarative artifacts and a GitHub workflow.

### 2.5 Security by Design

Security controls must be incorporated throughout the development and deployment lifecycle.

Secrets must never be committed to Git.

Container images and infrastructure changes must be validated before deployment.

### 2.6 Observability by Default

Applications and platform components should expose metrics, logs, and traces whenever applicable.

OpenTelemetry is the standard instrumentation and telemetry integration approach.

### 2.7 Reproducibility

The platform must support repeatable provisioning, configuration, deployment, and recovery.

Versions of tools, providers, dependencies, and container images must be controlled.

## 2.8 Domain and DNS Management

- The platform must use a real publicly registered domain.
- Domain registration and DNS hosting must be independent responsibilities.
- Namecheap is the selected domain registrar.
- Cloudflare is the selected public DNS provider.
- Technitium is the internal DNS provider.
- Split-horizon DNS must support internal and external resolution.
- Domain names must be parameterized and never hardcoded in reusable infrastructure modules.
- DNS credentials and API tokens must never be committed to Git.
- External access must use controlled exposure mechanisms.
- TLS certificates must use automated issuance and renewal.
- DNS ownership and record management must be documented and reproducible.

## 3. Development Lifecycle

All significant capabilities should follow this lifecycle:

1. Specify
2. Clarify
3. Design
4. Plan
5. Implement
6. Verify
7. Release

## 4. Engineering Standards

- Prefer declarative configuration over imperative scripts.
- Use reusable Terraform modules and Ansible roles.
- Use Helm for reusable Kubernetes application packaging.
- Validate application contracts using JSON Schema.
- Use automated tests for critical platform behavior.
- Document architectural decisions using ADRs.
- Require code review for changes to protected branches.
- Avoid duplicated configuration and conflicting ownership.

## 5. Change Management

Every significant change must identify:

- The specification being addressed.
- The expected behavior.
- Acceptance criteria.
- Implementation tasks.
- Validation strategy.
- Security and operational impact.

## 6. Definition of Done

A capability is considered complete when:

- Its specification is updated.
- Acceptance criteria are satisfied.
- Implementation is version-controlled.
- Automated validation passes.
- Security implications are addressed.
- Documentation is updated.
- The change is reviewable and reproducible.