variable "image" {
  type = string
}

variable "environment" {
  type    = string
  default = "staging"
}

variable "external_port" {
  type    = number
  default = 8080
}