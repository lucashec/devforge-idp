# DNS Architecture

## Public DNS

**Provider:** Cloudflare

### Responsibilities

- Public DNS zones.
- Public DNS records.
- External application resolution.

## Internal DNS

**Provider:** Technitium

### Responsibilities

- Internal DNS resolution.
- Split-horizon DNS.
- Local service discovery.
- Forwarding external DNS queries.

## DNS Resolution Strategy

### Internal Clients

```text
Application -> Technitium -> Traefik