output "platform_domain" {
  description = "Configured platform domain."
  value       = var.platform_domain
}

output "docker_network_id" {
  description = "ID of the shared Docker infrastructure network."
  value       = module.docker_network.id
}

