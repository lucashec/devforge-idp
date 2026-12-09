terraform {
  required_providers {
    docker = {
      source = "kreuzwerker/docker"
    }
  }
}

resource "docker_network" "forge" {
  name   = var.name
  driver = "bridge"

  ipam_config {
    subnet = var.subnet
  }
}

