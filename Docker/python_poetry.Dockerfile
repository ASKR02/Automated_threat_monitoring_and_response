ARG IMAGE_REGISTRY=${IMAGE_REGISTRY:-""}
ARG IMAGE_NAME=${IMAGE_NAME:-"python:3.13.0-slim"}

FROM ${IMAGE_REGISTRY}${IMAGE_NAME}

ARG POETRY_VERSION="2.1.3"
ARG NUITKA_VERSION="4.0.3"

RUN python -m pip install \
    poetry==${POETRY_VERSION} \
    --no-cache-dir \
    --trusted-host pypi.org \
    --trusted-host files.pythonhosted.org \
    && poetry config virtualenvs.create false

RUN python -m pip install \
    Nuitka==${NUITKA_VERSION} \
    --trusted-host pypi.org \
    --trusted-host files.pythonhosted.org