group "default" {
  targets = ["poetry_nuitka", "server"]
}

target "server" {
  context    = "."
  dockerfile = "Docker/Dockerfile"
  target     = "production"
  tags       = ["automated-threat-monitoring/server:latest"]
}

target "poetry_nuitka" {
  context    = "."
  dockerfile = "Docker/python_poetry.Dockerfile"
  tags       = ["python:poetry_nuitka_3.13"]
}
