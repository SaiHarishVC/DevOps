# Django Calculator

A web calculator built with Django and run in Docker. It supports + - * /,
parentheses, decimals, clear and backspace, keyboard input and a history of
recent calculations. It evaluates input with its own parser, not eval().

## Run with Docker
    docker build -t calculator .
    docker run --rm -p 8000:8000 calculator

Open http://localhost:8000 or http://127.0.0.1:8000/ . History is deleted when the container stops.

## What each file does

| File | Purpose |
|---|---|
| manage.py | Runs Django commands (migrate, test, runserver) |
| requirements.txt | Python packages to install |
| Dockerfile | Steps to build and start the container |
| .dockerignore | Files left out of the image |
| .env.example | Template for your settings |
| README.md | This guide |
| config/__init__.py | Marks config as a Python package |
| config/settings.py | Project settings, read from environment variables |
| config/urls.py | Top-level URL routing |
| config/wsgi.py | Entry point that Gunicorn loads |
| calculator/__init__.py | Marks calculator as a Python package |
| calculator/apps.py | Registers the app's configuration |
| calculator/evaluator.py | Safely works out expressions |
| calculator/models.py | Database table for history |
| calculator/views.py | Handles page, calculation and history requests |
| calculator/urls.py | Maps URLs to views |
| calculator/tests.py | Automated tests |
| calculator/migrations/__init__.py | Marks the migrations package |
| calculator/migrations/0001_initial.py | Creates the history table |
| calculator/templates/calculator/index.html | Page layout and buttons |
| calculator/static/calculator/style.css | Appearance |
| calculator/static/calculator/app.js | Button, keyboard and server communication |

## Commands explained

### python manage.py collectstatic --noinput
Copies all static files (CSS, JavaScript) into the `staticfiles` folder, where
WhiteNoise serves them. `--noinput` means "don't ask questions", needed because
nobody can type answers during a Docker build. Runs at build time.

### python manage.py migrate && gunicorn config.wsgi:application --bind 0.0.0.0:8000 --preload
Runs each time the container starts.

| Part | Meaning |
|---|---|
| python manage.py migrate | Creates or updates the database tables |
| && | Run the next command only if the previous one succeeded |
| gunicorn | The web server that runs the app |
| config.wsgi:application | Load `application` from config/wsgi.py |
| --bind 0.0.0.0:8000 | Listen on port 8000 on all of the container's network interfaces |
| --preload | Load the app once before starting worker processes |

## Settings (.env)
Optional for local use. To customise:

    cp .env.example .env    # then edit it
    docker run --rm -p 8000:8000 --env-file .env calculator

| Variable | Meaning |
|---|---|
| DJANGO_SECRET_KEY | Private key for signing data. Set a long random value |
| DJANGO_DEBUG | 1 shows detailed errors. Keep 0 on a server |
| DJANGO_ALLOWED_HOSTS | Domains or IPs allowed to reach the app, comma separated |
| DJANGO_CSRF_TRUSTED_ORIGINS | Trusted origins, e.g. https://calc.example.com |
| DJANGO_SECURE_COOKIES | 1 only when using HTTPS |

## Run without Docker (macOS/Linux)
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    python manage.py migrate
    DJANGO_DEBUG=1 python manage.py runserver

## Tests
    python manage.py test

## API
- POST /api/calculate/ with {"expression": "(2+3)*4"} (CSRF token required)
- GET or DELETE /api/history/ (history is per browser session)