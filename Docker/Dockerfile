#ARG IMAGE_REGISTRY=${IMAGE_REGISTRY:-""}
#ARG IMAGE_NAME=${IMAGE_NAME:-"python:poetry_nuitka_3.13"}
#
#FROM ${IMAGE_REGISTRY}${IMAGE_NAME} AS base
#
#RUN apt-get update \
#    && apt-get install -y --no-install-recommends patchelf build-essential \
#    && rm -rf /var/lib/apt/lists/*
#
#ENV PYTHONDONTWRITEBYTECODE=1 \
#    PYTHONUNBUFFERED=1
#
#WORKDIR /app
#
#COPY pyproject.toml poetry.lock ./
#RUN poetry install --only main --no-interaction --no-ansi
#
#FROM base AS source
#WORKDIR /app
#COPY main.py ./main.py
#COPY src ./src
#COPY data ./data
#COPY urls.txt ./urls.txt
#
#FROM source AS build
#WORKDIR /app/src
#RUN python -m nuitka --nofollow-imports --static-libpython=no --remove-output --output-dir=build --jobs=4 \
#    --include-package-data=analyze \
#    --include-package-data=reporting \
#    --include-package-data=response \
#    --include-package-data=routers \
#    --include-package-data=vizualize \
#    --include-module=main \
#    main.py
#
#
#FROM python:3.13.0-slim AS production
#WORKDIR /app
#
#COPY --from=build /app/src/build/main.bin ./main.bin
#COPY --from=source /app/data ./data
#
#RUN chmod +x main.bin && mkdir -p output
#
#CMD ["./main.bin"]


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
COPY urls.txt ./urls.txt

FROM source AS build
WORKDIR /app
RUN python -m nuitka --onefile --output-filename=main.bin main.py


FROM python:3.13.0-slim AS production
WORKDIR /app

COPY --from=build /app/main.bin ./main.bin
COPY --from=source /app/data ./data

RUN chmod +x /app/main.bin && mkdir -p /app/output

CMD ["./main.bin"]


#ARG IMAGE_REGISTRY=${IMAGE_REGISTRY:-""}
#ARG IMAGE_NAME=${IMAGE_NAME:-"python:poetry_nuitka_3.13"}
#
#FROM ${IMAGE_REGISTRY}${IMAGE_NAME} AS base
#
#ENV PYTHONDONTWRITEBYTECODE=1 \
#    PYTHONUNBUFFERED=1
#
#WORKDIR /app
#
#COPY pyproject.toml poetry.lock ./
#RUN poetry install --only main --no-interaction --no-ansi
#
#FROM base AS source
#WORKDIR /app
#COPY main.py ./main.py
#COPY src ./src
#COPY data ./data
#COPY urls.txt ./urls.txt
#
#FROM source AS production
#WORKDIR /app
#
#RUN chmod +x /app/main.py && mkdir -p /app/output
#
#CMD ["poetry", "run", "python", "main.py"]
