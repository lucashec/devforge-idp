# Phase 8 — End-to-End Validation

## Goal

Verify the platform's user-facing deployment path and operational controls
across the local K3d cluster: application onboarding, Argo CD reconciliation,
DNS/TLS, observability signal delivery, and recoverability.

## Test approach

- CI runs repository validators and unit tests without requiring cluster
  credentials or modifying live infrastructure.
- An operator explicitly runs the opt-in live test against the fixed
  `k3d-forge` context and a previously onboarded test application.
- The live test checks node and Argo CD health, workload availability,
  application DNS/TLS, and delivery/query of unique synthetic OTLP metrics,
  logs, and traces. It creates no Kubernetes resources; it temporarily opens
  localhost-only `kubectl port-forward` processes and emits test telemetry.
- DNS and TLS checks use the operator's configured application hostname and
  the operating system trust store. The optional expected IP check is only
  appropriate for direct DNS records; omit it for proxied or tunnel records.
- Backup/recovery is a controlled drill on a disposable cluster, not a
  destructive automated test against the home-lab cluster.

## Preconditions and known dependencies

- Phases 5–7 are reconciled and their runtime acceptance criteria are met.
- A dedicated test application has completed the reviewed onboarding workflow,
  is deployed by Argo CD, and exposes an HTTPS ingress.
- Internal or public DNS for the test hostname is provisioned and resolves
  from the machine running the test.
- A trusted certificate is issued for the hostname.
- The sealed Sealed Secrets key backup is available outside the repository for
  the isolated restore drill.

The current platform has not completed live DNS-provider reconciliation or
TLS issuance. Do not mark Phase 8 complete or treat those acceptance checks as
passed until these prerequisites are implemented and verified.

## Acceptance criteria

- Repository CI passes all phase validators and focused unit tests.
- All K3d nodes are Ready and the GitOps root, Phase 6, Phase 7, and test
  application Argo CD Applications report Synced and Healthy.
- The test Deployment has all requested replicas available, and its Service
  and Ingress route the configured hostname.
- The hostname resolves as expected and TLS validation succeeds without
  disabling certificate verification.
- Synthetic OTLP metrics, logs, and traces sent to the Collector are queryable
  in Prometheus, Loki, and Tempo. Collector export alert rules are loaded.
- A documented restore drill on a disposable cluster restores the Sealed
  Secrets key, decrypts an existing test SealedSecret, and restores a
  representative persistent volume from a verified backup.
- Operational evidence is retained outside the repository with timestamps,
  tested commit, cluster context, application name, and outcomes.

Phase 8 remains In Progress until all criteria have been exercised on K3d,
including DNS/TLS and backup restoration.
