group "default" {
  targets = ["server"]
}

target "server" {
  context    = "."
  dockerfile = "Docker/Dockerfile"
  target     = "production"
  tags       = ["automated-threat-monitoring/server:latest"]
}

