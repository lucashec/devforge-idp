# Forge IDP — Network Topology

## 1. Network Architecture

The initial platform runs on a Docker-based Home Lab.

K3d provides the Kubernetes runtime.

## 2. Network Components

### Public DNS

Provider: Cloudflare.

Responsibilities:
- Public DNS zone management.
- Public hostname resolution.
- Tunnel hostname records.

### Internal DNS

Provider: Technitium.

Responsibilities:
- Internal hostname resolution.
- Split-horizon DNS.
- Local service discovery.
- External DNS forwarding.

### External Connectivity

Provider: Cloudflare Tunnel.

Responsibilities:
- Secure outbound connectivity from the Home Lab.
- External application access.
- No inbound router port forwarding requirement.

### Ingress

Provider: Traefik.

Responsibilities:
- HTTP and HTTPS routing.
- Kubernetes ingress integration.
- Host-based application routing.
- TLS termination when configured.

## 3. Traffic Flows

### Internal Access

Client
-> Technitium DNS
-> Local Traefik endpoint
-> Kubernetes Service
-> Application Pod

### External Access

External Client
-> Cloudflare DNS
-> Cloudflare Edge
-> Cloudflare Tunnel
-> Traefik
-> Kubernetes Service
-> Application Pod

## 4. DNS Strategy

The platform uses Split-horizon DNS.

The same application hostname can resolve differently depending on the client's network location.

Internal DNS records must resolve to the local Traefik endpoint.

Public DNS records must resolve through the Cloudflare Tunnel configuration.

## 5. Network Security

- No unnecessary inbound ports on the Home Lab router.
- Administrative services must require authentication.
- Internal-only services must not have public tunnel routes.
- Tunnel credentials must be stored securely.
- DNS API tokens must have the minimum required permissions.

## 6. Addressing

All network addresses, interfaces, and domain names must be configurable.

No private IP address or production domain must be hardcoded into reusable modules.