# Domain Management

## Registrar

Namecheap.

## DNS Provider

Cloudflare.

## Domain Configuration

The domain must be configurable using the `PLATFORM_DOMAIN` environment variable.

## Naming Convention

- `forge.${PLATFORM_DOMAIN}`
- `argocd.${PLATFORM_DOMAIN}`
- `grafana.${PLATFORM_DOMAIN}`
- `prometheus.${PLATFORM_DOMAIN}`
- `app.apps.${PLATFORM_DOMAIN}`

## Requirements

- No hardcoded domain names.
- Automated DNS record management.
- Internal and external resolution.
- Secure API credentials.