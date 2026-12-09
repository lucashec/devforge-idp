# Forge IDP — Developer User Journeys

## Journey 1 — Application Onboarding

Actor: Application Developer.

Goal: Register a new application on the platform.

Steps:
1. Create an application repository.
2. Add a Dockerfile.
3. Add the `app.yaml` platform contract.
4. Push the repository to GitHub.
5. GitHub Actions validates the application contract.
6. GitHub Actions builds the container image.
7. The image is published to GHCR.
8. The platform registers the application in the GitOps configuration.
9. ArgoCD detects the new desired state.
10. Kubernetes deploys the application.
11. Ingress and DNS configuration are applied according to the exposure policy.
12. Application telemetry becomes available.

Expected outcome:
The application is deployed without manually creating Kubernetes resources.

## Journey 2 — Application Update

Actor: Application Developer.

Goal: Release a new application version.

Steps:
1. Commit application changes.
2. Push changes to GitHub.
3. CI validates and builds the application.
4. A new image is published to GHCR.
5. The GitOps desired state is updated with the new image reference.
6. ArgoCD reconciles the change.
7. The new version becomes available.

Expected outcome:
A traceable and repeatable deployment.

## Journey 3 — Platform Administration

Actor: Platform Engineer.

Goal: Provision or update platform infrastructure.

Steps:
1. Update Terraform or Ansible configuration.
2. Submit a pull request.
3. Automated validation runs.
4. Review and approve the change.
5. Execute the appropriate provisioning or configuration workflow.
6. Verify platform health.
7. Document relevant architectural changes.

Expected outcome:
Infrastructure changes are controlled and reproducible.

## Journey 4 — Application Operations

Actor: Developer or Platform Engineer.

Goal: Diagnose an application problem.

Steps:
1. Open the application dashboard.
2. Inspect metrics and resource utilization.
3. Review centralized logs.
4. Inspect distributed traces when available.
5. Correlate application and platform telemetry.
6. Apply a corrective change through the appropriate repository.

Expected outcome:
Operational troubleshooting through centralized observability.