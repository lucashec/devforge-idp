module "docker_network" {
  source = "./modules/docker-network"

  name     = var.network_name
  subnet   = var.network_subnet
}

