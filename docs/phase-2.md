# Phase 2 — Infrastructure Foundation

## Prerequisites

- Docker Engine with Docker Compose v2.
- Terraform 1.6 or later.
- Ansible 2.15 or later.
- A local host with TCP/UDP port 53 available.

## Docker

Copy the environment template:

```bash
cp infrastructure/.env.example infrastructure/.env
```

Set `TECHNITIUM_ADMIN_PASSWORD`, then create the Terraform-owned Docker network and start the DNS foundation:

```bash
cd infrastructure/terraform
terraform init
terraform apply
cd ../..
```

```bash
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml up -d technitium
```

To enable external connectivity, set `CLOUDFLARE_TUNNEL_TOKEN` and start the tunnel:

```bash
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml --profile external up -d
```

Stop the infrastructure:

```bash
docker compose --env-file infrastructure/.env -f infrastructure/docker-compose.yml down
```

## Terraform

Initialize and apply the Docker network module:

```bash
cd infrastructure/terraform
terraform init
terraform plan
terraform apply
```

Destroy the network:

```bash
terraform destroy
```

Set `platform_domain` and `network_subnet` with Terraform variables or a `terraform.tfvars` file. Do not commit credential-bearing variable files.

## Ansible

Run the local foundation bootstrap:

```bash
ansible-playbook -i infrastructure/ansible/inventory/local.yml infrastructure/ansible/playbooks/bootstrap.yml
```

Override `forge_platform_domain` with `-e` or a host variable. The foundation role rejects the example domain.

## Validation

Run repository and Phase 2 validation:

```bash
make validate
make validate-phase2
```
