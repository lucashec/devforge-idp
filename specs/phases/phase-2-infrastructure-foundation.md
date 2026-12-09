# Phase 2 — Infrastructure Foundation

## Goal

Establish the reproducible local infrastructure foundation required by Forge IDP.

## Deliverables

- Parameterized Docker Compose services.
- Reusable Terraform Docker network module.
- Idempotent Ansible Docker and foundation roles.
- Internal Technitium DNS service.
- Optional Cloudflare Tunnel service.
- Environment and secret handling.

## Acceptance Criteria

- No credentials or private keys are committed.
- Environment-specific values are supplied through `.env.example` or inventory variables.
- The Docker network and infrastructure services can be recreated.
- Technitium uses persistent storage.
- Cloudflare Tunnel is opt-in and cannot start without a tunnel token.
- DNS and platform domains are not hardcoded in reusable configuration.
- Infrastructure commands are documented.

## Secret Boundaries

Required runtime secrets:

- `TECHNITIUM_ADMIN_PASSWORD`
- `CLOUDFLARE_TUNNEL_TOKEN`

Secrets must be injected from an ignored environment file or secret manager.

