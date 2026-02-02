# Bookstore SSR UI (Django + Tailwind + HTMX)

## Setup
```powershell
pip install django>=4 mysqlclient
```

## Environment
```powershell
$env:DB_ENGINE='django.db.backends.mysql'
$env:DB_NAME='ass3_db'
$env:DB_USER='root'
$env:DB_PASSWORD='080997'
$env:DB_HOST='localhost'
$env:DB_PORT='3306'
```

## Run
```powershell
python manage.py runserver
```

## Tailwind
This UI uses Tailwind via CDN for speed (no build step). If you prefer `django-tailwind`, replace the CDN in `templates/base.html` and add Tailwind build steps.

## HTMX
HTMX is included via CDN in `templates/base.html`. Cart updates and book filters use HTMX for partial refresh.

## Roles
Role-based access uses `UserRole` + `Role` tables. Accepted role names: `CUSTOMER`, `ADMIN`, `INVENTORY_STAFF`.

## Routes
See `store/urls.py` for SSR routes. API routes remain under `/api/`.
