.PHONY: install migrate run test check worker beat

install:
	python -m pip install -r requirements.txt

migrate:
	python manage.py migrate

run:
	python manage.py runserver

test:
	python manage.py test

check:
	python manage.py check
	python manage.py makemigrations --check --dry-run

worker:
	celery -A config worker --loglevel=info

beat:
	celery -A config beat --loglevel=info
