# VoltWise — Electricity Operations & Energy Monitoring

VoltWise is a full-stack Django application for managing electricity sites, electrical assets, meter readings, power-quality alerts, maintenance workflows, tariffs, and consumption invoices. It includes a public product site and an authenticated operational workspace.

## Technology

- **Python:** 3.12+
- **Django:** 6.1.4
- **Django REST framework:** 3.18.3
- **Database:** SQLite by default; PostgreSQL supported
- **Background processing:** Celery, with eager task execution enabled by default for local development; Redis-backed workers supported
- **Frontend:** Django Template Engine with responsive custom CSS
- **Static/media:** WhiteNoise for static assets; local media storage by default

The project pins current stable Django and DRF releases at the time of writing. See the official [Django download and supported-version page](https://www.djangoproject.com/download/) and [Django REST framework release notes](https://www.django-rest-framework.org/community/release-notes/).

## Feature overview

### Public and authenticated areas

- Public landing page, platform overview, and electricity field guide.
- User registration, login, logout, and editable profile.
- Authenticated dashboard showing accessible sites, active assets, aggregate consumption, open alerts, recent readings, and maintenance work.
- Site-level access control: site owners and explicitly assigned members can access an energy site's records. Site managers can perform site administration actions.
- Custom user model (`accounts.User`) extending Django's `AbstractUser` with unique email, phone, organization, and account role.

### Electricity domain

- Energy sites with owner, members, timezone, location, and installed capacity.
- Electrical assets (smart meters, transformers, solar arrays, battery storage, generators, and other equipment), unique serial numbers, assignments, and tags.
- Meter readings for energy (kWh), voltage (V), current (A), and power factor.
- Automated power-quality evaluation. The task service creates an alert for voltage outside the default 207–253 V operating band or power factor below 0.85.
- Maintenance tickets with assignment, watchers, priority, status, due date, optional attachment, and resolution notes.
- Effective-dated energy tariffs and consumption invoices. Invoice totals are computed from consumption multiplied by the applicable rate.

### Application architecture

The six Django apps each have a defined responsibility:

| App | Responsibility |
|---|---|
| `accounts` | Custom user model, profiles, registration, authentication, and access groups |
| `core` | Public pages, dashboard, shared services, template tags, and error handlers |
| `assets` | Sites, site membership, equipment inventory, tags, and site access rules |
| `monitoring` | Meter readings, power-quality alerts, Celery tasks, and REST API |
| `billing` | Tariffs, invoices, and billing calculations |
| `operations` | Maintenance tickets and work-order workflows |

The relational schema includes multiple foreign-key relationships and many-to-many relationships for site members, asset tags, and ticket watchers. `core.TimeStampedModel` provides a reusable abstract base class.

## Quick start (SQLite — no external services)

### Requirements

- Python 3.12 or later
- `pip`

SQLite is the default database, and Celery tasks run eagerly by default. You do not need PostgreSQL, Redis, or a mail server to start the application locally.

### Setup

```bash
# 1. Move into the project directory
cd voltwise

# 2. Create and activate a virtual environment
python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1

# 3. Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# 4. Create your local configuration
cp .env.example .env
# Edit DJANGO_SECRET_KEY in .env before deployment.

# 5. Apply the included database migrations
python manage.py migrate

# 6. Create an administrator account
python manage.py createsuperuser

# 7. Start the development server
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. Register a standard account through the public registration page, or sign in with the administrator account you created. The admin site is at <http://127.0.0.1:8000/admin/>.

The initial migrations are included in the repository. You should not need to generate migrations during the normal setup process.

## Environment variables

All configuration is loaded from the project-root `.env` file and can also be supplied as operating-system environment variables. `.env` is intentionally excluded from version control.

| Variable | Local default | Purpose |
|---|---|---|
| `DJANGO_SECRET_KEY` | Development-only fallback | Django signing key. A temporary random key is generated when omitted in DEBUG mode; set a persistent long random secret for shared or production environments. |
| `DJANGO_DEBUG` | `True` | Enables Django debug mode. Set `False` in deployment. |
| `DJANGO_ALLOWED_HOSTS` | `127.0.0.1,localhost` | Comma-separated allowed hostnames. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Empty | Comma-separated trusted origins including scheme, e.g. `https://portal.example.com`. |
| `DB_ENGINE` | `sqlite` | Use `sqlite` or `postgresql`. |
| `DB_NAME` | `db.sqlite3` | SQLite filename or PostgreSQL database name. |
| `DB_USER` | `voltwise` | PostgreSQL username. |
| `DB_PASSWORD` | `change-me` | PostgreSQL password. |
| `DB_HOST` | `127.0.0.1` | PostgreSQL hostname. |
| `DB_PORT` | `5432` | PostgreSQL port. |
| `DATABASE_URL` | Empty | Optional `sqlite:///...` or `postgresql://user:password@host:5432/name` connection string. Takes precedence over `DB_*`. |
| `CELERY_TASK_ALWAYS_EAGER` | `True` | Runs task calls immediately for local development. Set `False` to use a worker. |
| `CELERY_BROKER_URL` | `redis://127.0.0.1:6379/0` | Celery broker connection string. Not required while eager execution is enabled. |
| `CELERY_RESULT_BACKEND` | Falls back to broker URL | Optional Celery result backend. |
| `EMAIL_BACKEND` | Django console backend | Email backend. The console backend prints messages to the runserver terminal. |
| `EMAIL_HOST` | Empty | SMTP host when SMTP delivery is configured. |
| `EMAIL_PORT` | `587` | SMTP port. |
| `EMAIL_HOST_USER` | Empty | SMTP username. |
| `EMAIL_HOST_PASSWORD` | Empty | SMTP credential. |
| `EMAIL_USE_TLS` | `True` | Enables SMTP TLS. |
| `DEFAULT_FROM_EMAIL` | `VoltWise <noreply@example.com>` | Default sender address. |
| `SECURE_SSL_REDIRECT` | `True` when DEBUG is disabled | Redirects HTTP requests to HTTPS in production; Compose disables it for its local HTTP gateway. |
| `SESSION_COOKIE_SECURE` | `True` when DEBUG is disabled | Restricts session cookies to HTTPS; set `False` only for local HTTP testing. |
| `CSRF_COOKIE_SECURE` | `True` when DEBUG is disabled | Restricts CSRF cookies to HTTPS; set `False` only for local HTTP testing. |
| `SECURE_HSTS_SECONDS` | `31536000` when DEBUG is disabled | HSTS max-age in seconds. Enable only when the domain is permanently served over HTTPS. |
| `POSTGRES_DB` | `voltwise` | Docker Compose PostgreSQL database name. |
| `POSTGRES_USER` | `voltwise` | Docker Compose PostgreSQL user. |
| `POSTGRES_PASSWORD` | Sample-only value | Docker Compose PostgreSQL password; replace before use. |

The `.env.example` file contains a complete local sample. Never commit real secrets or production credentials.

## PostgreSQL configuration

Install PostgreSQL and create a database/user, then update `.env`:

```dotenv
DB_ENGINE=postgresql
DB_NAME=voltwise
DB_USER=voltwise
DB_PASSWORD=your-strong-password
DB_HOST=127.0.0.1
DB_PORT=5432
```

Alternatively, set `DATABASE_URL`:

```dotenv
DATABASE_URL=postgresql://voltwise:your-strong-password@127.0.0.1:5432/voltwise
```

Then run:

```bash
python manage.py migrate
python manage.py runserver
```

The project uses Django's ORM and parameterized query APIs. No user-supplied SQL is interpolated into database queries.

## Background task processing

The default local configuration sets `CELERY_TASK_ALWAYS_EAGER=True`, so a new reading is evaluated immediately without requiring a message broker. This keeps local installation and functional testing self-contained while using the same Celery task implementation.

For asynchronous processing, start Redis and change the configuration:

```dotenv
CELERY_TASK_ALWAYS_EAGER=False
CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/1
```

In another terminal, with the virtual environment active:

```bash
celery -A config worker --loglevel=info
```

Implemented tasks:

- `monitoring.tasks.evaluate_meter_reading(reading_id)` — evaluates new meter readings and creates a linked alert when a threshold is exceeded.
- `monitoring.tasks.create_daily_operations_digest()` — returns an operational summary of unacknowledged alerts and affected assets; Celery Beat schedules it daily at 07:00 in the configured application timezone.

## REST API

The REST framework router exposes an authenticated meter-reading endpoint:

- `GET /api/v1/readings/` — list readings for sites accessible to the signed-in user.
- `POST /api/v1/readings/` — create a reading for an asset accessible to the signed-in user.
- `GET /api/v1/readings/{id}/` — retrieve a reading.
- `PUT/PATCH /api/v1/readings/{id}/` — update an accessible reading.
- `DELETE /api/v1/readings/{id}/` — delete an accessible reading.

The API uses Django session authentication or HTTP Basic authentication and requires an authenticated user. Querysets and serializer validation enforce site-level access. A POST body uses `asset`, `recorded_at`, `energy_kwh`, `voltage_v`, `current_a`, and `power_factor`; `notes` is optional. Example:

```json
{
  "asset": 1,
  "recorded_at": "2026-12-01T10:15:00Z",
  "energy_kwh": "12.450",
  "voltage_v": "230.00",
  "current_a": "5.40",
  "power_factor": "0.960",
  "notes": "Routine morning measurement"
}
```

For browser-based API access, sign in through the Django session and visit <http://127.0.0.1:8000/api/v1/readings/>.

## User groups and permissions

After migrations, VoltWise creates two Django auth groups:

- **Energy Operators** — Django permissions for operational site/equipment work, meter readings, power-quality alerts, and maintenance tickets. Site owners and members with the Manager role can change site configuration and acknowledge alerts; members with the Operator role can submit readings and maintenance work.
- **Energy Analysts** — read-only access to accessible sites, assets, readings, alerts, tariffs, invoices, and maintenance tickets. The read-only policy is enforced in web views and API write permissions, not only in the admin permission list.

Review or adjust these groups under **Admin → Authentication and Authorization → Groups**. The project also uses object-level site access: owning a site or being a site member is required to retrieve that site's records. A member's site role (Manager, Operator, or Viewer) determines which operational write actions are available; group membership does not grant access to another user's site data.

## Static and media files

- Custom responsive CSS is stored under `static/css/`.
- Django's static-file finder serves assets during local development.
- `python manage.py collectstatic` collects assets into `staticfiles/`; WhiteNoise is configured to serve collected static files in a production WSGI deployment.
- User-uploaded profile images and maintenance attachments are stored below `MEDIA_ROOT` (`media/`) by default. The Docker Compose Nginx gateway serves this directory from a persistent volume; in another deployment, mount it behind your reverse proxy or use object storage.
- Maintenance attachments are limited to 5 MB and accepted file types are PDF, JPEG, PNG, and WebP.

## Tests and quality checks

Run the test suite:

```bash
python manage.py test
```

The project includes more than 15 tests covering registration, password validation, public/private access, site ownership and membership, asset form behavior, meter-reading validation, alert tasks, API authentication and scoping, invoice calculations, tariff date validation, and maintenance-ticket business rules.

Useful development commands:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py showmigrations
python manage.py collectstatic --noinput
```

## Docker deployment (PostgreSQL + Redis)

The included Compose stack starts PostgreSQL, Redis, the Django web process, a Celery worker, Celery Beat, and an Nginx gateway. Copy `.env.example` to `.env`, replace `DJANGO_SECRET_KEY` and `POSTGRES_PASSWORD`, then run:

```bash
docker compose up --build
```

The web container applies migrations and collects static files before starting Gunicorn. The worker processes queued jobs and Beat schedules the daily operations digest. An Nginx gateway exposes <http://127.0.0.1:8000/>, proxies application traffic, and serves uploaded media from the persistent media volume. WhiteNoise serves collected static assets from the Django web process.

For a production deployment, also configure HTTPS, a production-quality secret manager, persistent media storage, database backups, log aggregation, email delivery, and a process supervisor. Set `DJANGO_DEBUG=False`, define `DJANGO_ALLOWED_HOSTS`, and set `DJANGO_CSRF_TRUSTED_ORIGINS` to the canonical HTTPS origin.

## Security notes

- CSRF middleware and template tokens protect state-changing browser forms.
- Django template autoescaping is enabled; user-generated text is not marked safe.
- The ORM is used for database access, with whitelisted sort/filter parameters.
- Site and asset querysets are scoped to the authenticated user; API serializer validation independently verifies asset access.
- Sensitive settings are environment-driven. Secure cookies, HSTS, SSL redirect, and content-type protections are enabled when `DJANGO_DEBUG=False`.
- Delete operations use explicit confirmation pages. Site deletion is blocked with a user-facing message when protected billing records depend on the site.

## Project tree

```text
voltwise/
├── accounts/       # Custom user, profile, registration, group permissions
├── assets/         # Sites, memberships, equipment, tags, access rules
├── billing/        # Tariffs and invoices
├── config/         # Django settings, URLs, ASGI/WSGI, Celery app
├── core/           # Public pages, dashboard, shared services and tags
├── monitoring/     # Readings, alerts, DRF API, Celery tasks
├── operations/     # Maintenance tickets
├── static/         # Responsive CSS
├── templates/      # Shared layout and app templates
├── deploy/         # Nginx media-serving configuration
├── media/          # Local uploads (created at runtime)
├── manage.py
├── requirements.txt
└── docker-compose.yml
```
