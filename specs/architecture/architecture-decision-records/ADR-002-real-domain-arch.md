# ADR-002 — Real Domain and DNS Architecture

## Status

Accepted — Initial architectural decision.

## Context

The Forge IDP platform requires consistent domain resolution for internal and external applications.

A local-only domain is insufficient because the platform should support public DNS, valid TLS certificates, and controlled external access.

## Decision

The platform will use:

- Namecheap for domain registration.
- Cloudflare for public DNS management.
- Technitium for internal DNS.
- Split-horizon DNS for internal and external resolution.
- Traefik as reverse proxy and Kubernetes ingress.
- Cloudflare Tunnel for controlled external connectivity.
- Let's Encrypt with DNS-01 for TLS certificates.

## Consequences

### Positive

- Real domain ownership.
- Valid public TLS certificates.
- No requirement to expose inbound router ports when using Cloudflare Tunnel.
- Centralized public DNS management.
- Consistent internal and external naming.

### Trade-offs

- Dependency on Cloudflare for selected networking capabilities.
- Additional DNS configuration.
- Secure management of API credentials.
- Need to coordinate public and internal DNS records.

## Implementation Notes

The actual domain will be registered in a future milestone.

All infrastructure configurations must use `PLATFORM_DOMAIN` as a parameter.

No real credentials or secrets may be committed to the repository.