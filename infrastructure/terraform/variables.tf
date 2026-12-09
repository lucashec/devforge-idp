variable "platform_domain" {
  description = "Registered platform domain."
  type        = string
  default     = "example.com"

  validation {
    condition     = length(trimspace(var.platform_domain)) > 0
    error_message = "platform_domain must not be empty."
  }
}

variable "network_name" {
  description = "Docker network shared by infrastructure services."
  type        = string
  default     = "forge-admin"
}

variable "network_subnet" {
  description = "Optional subnet for the Forge infrastructure network."
  type        = string
  default     = "172.30.0.0/24"
}

