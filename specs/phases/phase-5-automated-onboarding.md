# Phase 5 — Automated Application Onboarding

## Goal

Turn a validated `app.yaml` contract into a reviewed GitOps change that builds
an immutable GHCR image, generates Kubernetes resources, and lets Argo CD deploy
the merged desired state.

## Workflow and Ownership

1. The application repository calls the reusable onboarding workflow.
2. The workflow validates its contract against the platform JSON Schema and
   verifies that the declared source repository matches the caller.
3. The Phase 4 reusable workflow builds and publishes the image by commit SHA.
4. The generator pins the workload to the published image digest and produces
   a namespace, Deployment, Service, optional Ingress, and Argo CD Application.
5. The automation opens or updates a GitOps pull request; it never applies
   application resources directly.
6. After human approval and merge, the GitOps root Application reconciles the
   child Application and the child reconciles the application workload.

## Namespace and Resource Policy

- Each application name is lowercase DNS-compatible and at most 54 characters.
- Its namespace is exactly `forge-app-<application-name>`.
- The `forge-apps` AppProject only accepts this namespace prefix, the platform
  Git repository, and the resource kinds required by generated workloads.
- Plaintext Kubernetes Secrets are not generated or committed. Private GHCR
  images may reference a separately managed SealedSecret through
  `deployment.imagePullSecretName`; the contract does not generate registry
  credentials.

## DNS

The generator writes a DNS desired-state JSON file containing hostname and
exposure classification. It also labels generated Ingress resources with the
exposure policy. DNS provider reconciliation must run only after GitOps review
and merge. Technitium, Cloudflare DNS, and Cloudflare Tunnel API reconciliation
remain a separate acceptance item; this workflow does not claim that a JSON
record itself provisions DNS.

## Acceptance Criteria

- Invalid schema, source repository, namespace, hostname, or build paths fail
  with actionable errors before image publication.
- Pull requests validate contracts but do not publish images or create GitOps
  onboarding PRs.
- Successful main-branch runs publish an immutable image digest and generate
  reviewable, idempotent GitOps changes.
- Generated manifests use approved resource templates, digest-pinned images,
  least-privilege pod security defaults, and namespace-scoped resources.
- GitOps changes include source commit, image digest, environment,
  exposure/hostname, contract version, generated resources, and workflow link.
- Merge is the only path that enables Argo CD deployment.
- DNS desired-state records are generated; live provider provisioning is not
  complete until post-merge reconciliation is implemented and verified.

