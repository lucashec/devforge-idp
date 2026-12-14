# Phase 8 — End-to-End Validation Runbook

## Scope and safety

Static validators and unit tests run in CI. Live checks are opt-in and target
only the `k3d-forge` context. They do not create or delete Kubernetes
resources, but they send uniquely named synthetic metrics, logs, and traces
through the Collector. They start temporary localhost-only port forwards and
always stop those processes when the command exits.

Use a dedicated non-production test application. Do not test key restoration
or persistent-volume recovery against the working cluster.

## Repository checks

From the repository root, using the project virtual environment:

```bash
.venv/bin/python scripts/validate_phase8.py
.venv/bin/python -m unittest discover -s tests -v
```

In WSL, these commands assume the repository is under `/mnt/c/...`. On
Windows PowerShell use:

```powershell
.\.venv\Scripts\python.exe scripts\validate_phase8.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Live K3d test

Prerequisites:

- `kubectl` is configured with the `k3d-forge` context.
- The test application has completed contract validation, image publication,
  review/merge of its GitOps PR, and Argo CD deployment.
- The test ingress hostname resolves from the machine running the test and
  presents a trusted TLS certificate.
- All Phase 6 and Phase 7 Applications are Synced and Healthy.

Run the end-to-end checks from WSL/Linux/macOS:

```bash
python scripts/test_phase8_e2e.py \
  --application my-test-app \
  --hostname my-test-app.example.com
```

PowerShell:

```powershell
python scripts\test_phase8_e2e.py `
  --application my-test-app `
  --hostname my-test-app.example.com
```

Replace the example application and hostname with the deployed test
application values. For a direct internal DNS record with a known Traefik IP,
add `--expected-address 192.0.2.10` using the actual address. Do not use that
option for Cloudflare-proxied or tunnel hostnames. The test verifies the active context, Kubernetes nodes,
Argo CD sync/health states, application Deployment/Service/Ingress, DNS
resolution, and certificate chain/hostname. It sends uniquely tagged OTLP
signals and verifies the metric in Prometheus, log in Loki, trace in Tempo,
and Collector export alert rules.

`--skip-telemetry` can isolate infrastructure/DNS checks while diagnosing the
stack, but it does not satisfy Phase 8 acceptance. The script intentionally
fails if the application, hostname, cluster, or any required Phase 6/7
Application is absent or unhealthy.

## DNS and TLS evidence

The live test uses the host's configured resolver and normal certificate
verification. Keep its successful output with the hostname, resolver context,
certificate expiry, tested commit, and date. Do not weaken TLS verification
or use a self-signed certificate to make the check pass.

If DNS fails, complete Phase 5's post-merge Technitium/Cloudflare/Tunnel
reconciliation first. If TLS fails, implement and validate the DNS-01
certificate issuance path described in
[TLS certificate management](../specs/domains/dns-networking/tls-certificate-management.md).

## Backup and recovery drill

Perform this drill only in an isolated disposable K3d cluster. Use the
[Phase 7 key backup and restore procedure](phase-7.md#back-up-and-restore-the-sealing-key)
to restore the Sealed Secrets private key before installing/reconciling its
controller. Confirm that a known encrypted test SealedSecret decrypts into the
expected namespace and name.

Separately, back up a representative persistent volume using the actual
storage backup mechanism selected for the environment. Restore it to a new
claim in the disposable cluster, verify the expected test data, and record
the backup identifier, restore time, and verification result. Never restore
over the working cluster's claims as part of this test.

Store recovery evidence and encrypted backups in the approved location
outside Git. Record tested commit, disposable-cluster identifier, backup
identifiers, and pass/fail results. The local-path K3d StorageClass does not
itself provide backups; Phase 8 cannot pass the recovery criterion until an
actual backup/restore mechanism is available and exercised.

## Phase status

The Phase 8 validator checks repository wiring only. Phase 8 remains In
Progress until live onboarding, DNS/TLS, GitOps, observability, and disposable
cluster recovery drills pass. Phase 5–7 runtime gaps block completion.
