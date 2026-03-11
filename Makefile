install:
	poetry install

run:
	poetry run python main.py

build-bin:
	poetry run python -m nuitka --onefile --output-filename=main.bin main.py

docker-build:
	docker buildx bake -f docker-bake.hcl

docker-up:
	docker compose up

docker-down:
	docker compose down

