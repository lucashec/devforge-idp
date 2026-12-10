# Phase 4 — CI/CD and GitOps

## Goal

Provide a reusable application image build workflow, publish traceable images to
GHCR, install Argo CD with Helm, and establish the GitOps repository structure
and deployment project boundary.

## Architecture and Ownership

- GitHub Actions validates build inputs and builds/publishes application images.
- GHCR stores versioned application images.
- Helm installs Argo CD; Argo CD owns ongoing reconciliation of Git-managed
  Kubernetes application resources.
- The `forge-apps` Argo CD project limits application deployments to generated
  `forge-app-*` namespaces and the platform Git repository. It permits only
  Namespace as a cluster-scoped resource.
- Phase 4 does not automate app registration or update GitOps state; that is
  Phase 5.

## Deliverables

- Reusable GitHub Actions workflow for application image build and GHCR publish.
- Caller workflow template for application repositories.
- Argo CD Helm values and cross-platform bootstrap scripts.
- An Argo CD AppProject with restricted source and destination permissions.
- Initial GitOps repository structure and operating guide.

## Acceptance Criteria

- Application workflow inputs are validated before publication.
- Pull requests do not publish container images.
- Published images carry an immutable source-commit tag and expose the image
  digest as a reusable workflow output.
- GitHub Actions receives only `contents: read` and `packages: write` where
  needed.
- Argo CD is installed at an explicit chart version and can be bootstrapped
  repeatedly.
- The GitOps project allows only the configured platform repository,
  destination cluster, application namespace, and approved namespaced resource
  kinds.
- Argo CD installation and repository connection are documented.
- Application onboarding automation remains out of scope until Phase 5.

