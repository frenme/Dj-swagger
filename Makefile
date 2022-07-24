.PHONY: help build up down logs test migrate shell createsuperuser collectstatic

help:
	@echo "Available commands:"
	@echo "  build          Build Docker images"
	@echo "  up             Start all services"
	@echo "  down           Stop all services"
	@echo "  logs           Show logs"
	@echo "  test           Run tests"
	@echo "  migrate        Run database migrations"
	@echo "  shell          Open Django shell"
	@echo "  createsuperuser Create Django superuser"
	@echo "  collectstatic  Collect static files"

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

test:
	docker-compose exec web python -m pytest

migrate:
	docker-compose exec web python manage.py migrate

shell:
	docker-compose exec web python manage.py shell

createsuperuser:
	docker-compose exec web python manage.py createsuperuser

collectstatic:
	docker-compose exec web python manage.py collectstatic --noinput

dev:
	python manage.py runserver

install:
	pip install -r requirements.txt

test-local:
	python -m pytest

migrate-local:
	python manage.py migrate