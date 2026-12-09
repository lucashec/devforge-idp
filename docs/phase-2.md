# Phase 2 — Infrastructure Foundation Runbook

This runbook provisions and verifies the Phase 2 local infrastructure foundation.
Run commands from the repository root unless a step says otherwise.

## Prerequisites

- Docker Engine with Docker Compose v2.
- Terraform 1.6 or later.
- Ansible 2.15 or later for the Linux bootstrap.
- TCP/UDP port 53 available on the Docker host if publishing DNS.
- A registered domain for Ansible bootstrap.
- A Cloudflare Tunnel token only if testing external connectivity.

On Windows, run Ansible in a WSL Linux distribution. It configures the Linux
environment where it runs, not Windows itself.

## 1. Prepare environment variables

### macOS and Linux

```sh
cp infrastructure/.env.example infrastructure/.env
chmod 600 infrastructure/.env
${EDITOR:-vi} infrastructure/.env
```

### Windows PowerShell

```powershell
Copy-Item infrastructure\.env.example infrastructure\.env
notepad infrastructure\.env
```

In the local environment file, set `TECHNITIUM_ADMIN_PASSWORD` to a strong
password. Keep `CLOUDFLARE_TUNNEL_TOKEN` as the example value unless enabling
the tunnel. Replace it with a real token before starting Cloudflare Tunnel.
Never commit `infrastructure/.env`.

## 2. Create the Docker network with Terraform

Review the plan before applying. The default subnet can be changed with
`-var="network_subnet=..."` if it conflicts with an existing Docker network.

### macOS and Linux

```sh
terraform -chdir=infrastructure/terraform init
terraform -chdir=infrastructure/terraform fmt -check -recursive
terraform -chdir=infrastructure/terraform validate
terraform -chdir=infrastructure/terraform plan
terraform -chdir=infrastructure/terraform apply
docker network inspect forge-admin
```

### Windows PowerShell

```powershell
terraform -chdir=infrastructure/terraform init
terraform -chdir=infrastructure/terraform fmt -check -recursive
terraform -chdir=infrastructure/terraform validate
terraform -chdir=infrastructure/terraform plan
terraform -chdir=infrastructure/terraform apply
docker network inspect forge-admin
```

Terraform may prompt for approval during `apply`. Review the proposed network
before confirming.

## 3. Bootstrap the Linux host with Ansible

The current playbook installs and enables Docker on a supported Debian-family
Linux host. It rejects unsupported operating systems. Run it against a
disposable or intended platform host, not an arbitrary production machine.

### macOS and Linux

```sh
ansible-playbook \
  -i infrastructure/ansible/inventory/local.yml \
  infrastructure/ansible/playbooks/bootstrap.yml \
  -e forge_platform_domain=your-real-domain.example
```

### Windows PowerShell with WSL

Run this from the repository root in PowerShell. WSL must have Ansible
installed, and the repository must be accessible from that distribution.

```powershell
$wslRepo = (wsl.exe wslpath -a "$PWD").Trim()
wsl.exe --cd $wslRepo ansible-playbook `
  -i infrastructure/ansible/inventory/local.yml `
  infrastructure/ansible/playbooks/bootstrap.yml `
  -e forge_platform_domain=your-real-domain.example
```

Replace `your-real-domain.example` with the registered platform domain.

## 4. Start and verify Technitium DNS

### macOS and Linux

```sh
docker compose \
  --env-file infrastructure/.env \
  -f infrastructure/docker-compose.yml \
  up -d technitium
docker compose \
  --env-file infrastructure/.env \
  -f infrastructure/docker-compose.yml \
  ps
docker compose \
  --env-file infrastructure/.env \
  -f infrastructure/docker-compose.yml \
  logs technitium
```

### Windows PowerShell

```powershell
docker compose --env-file infrastructure\.env -f infrastructure\docker-compose.yml up -d technitium
docker compose --env-file infrastructure\.env -f infrastructure\docker-compose.yml ps
docker compose --env-file infrastructure\.env -f infrastructure\docker-compose.yml logs technitium
```

Open `http://localhost:5380` and verify that the Technitium admin interface is
available and accepts the password configured above.

If port 53 is unavailable, identify the service using it or choose another host
port with `TECHNITIUM_DNS_PORT`. The DNS service still listens on port 53
inside its container.

## 5. Optional: start Cloudflare Tunnel

Configure a real `CLOUDFLARE_TUNNEL_TOKEN` in `infrastructure/.env` first.
The tunnel is opt-in and requires its hostname routing to be configured in
Cloudflare.

### macOS and Linux

```sh
docker compose \
  --env-file infrastructure/.env \
  -f infrastructure/docker-compose.yml \
  --profile external up -d cloudflared
docker compose \
  --env-file infrastructure/.env \
  -f infrastructure/docker-compose.yml \
  logs cloudflared
```

### Windows PowerShell

```powershell
docker compose --env-file infrastructure\.env -f infrastructure\docker-compose.yml --profile external up -d cloudflared
docker compose --env-file infrastructure\.env -f infrastructure\docker-compose.yml logs cloudflared
```

Confirm the tunnel is connected in the Cloudflare dashboard. Do not expose
internal-only or administrative services through public tunnel routes.

## 6. Validate repository configuration

### macOS and Linux

```sh
make validate
make validate-phase2
```

### Windows PowerShell

```powershell
python -m json.tool specs/contracts/application.schema.json > $null
python scripts/validate_phase2.py
```

The Phase 2 validator also checks Docker Compose configuration and Terraform
formatting when those tools are installed.

## 7. Stop the services and remove the network

Stop containers before destroying the Docker network. The named Technitium
volume is retained by default when Compose is brought down.

### macOS and Linux

```sh
docker compose \
  --env-file infrastructure/.env \
  -f infrastructure/docker-compose.yml \
  --profile external down
terraform -chdir=infrastructure/terraform destroy
```

### Windows PowerShell

```powershell
docker compose --env-file infrastructure\.env -f infrastructure\docker-compose.yml --profile external down
terraform -chdir=infrastructure/terraform destroy
```

Review the Terraform destroy plan before confirming. To delete Technitium's
persistent data as well, remove the Compose volume separately; that operation
is destructive.
