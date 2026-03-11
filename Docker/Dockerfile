ARG IMAGE_REGISTRY=${IMAGE_REGISTRY:-""}
ARG IMAGE_NAME=${IMAGE_NAME:-"python:poetry_nuitka_3.13"}

FROM ${IMAGE_REGISTRY}${IMAGE_NAME} AS base

RUN apt-get update \
    && apt-get install -y --no-install-recommends patchelf build-essential \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml poetry.lock ./
RUN poetry install --only main --no-interaction --no-ansi

FROM base AS source
WORKDIR /app
COPY main.py ./main.py
COPY src ./src
COPY data ./data

FROM source AS build
WORKDIR /app
RUN python -m nuitka --onefile --output-filename=main.bin main.py


FROM python:3.13.0-slim AS production
WORKDIR /app

COPY --from=build /app/main.bin ./main.bin
COPY --from=source /app/data ./data

RUN chmod +x /app/main.bin && mkdir -p /app/output

CMD ["./main.bin"]
