# Run Instructions

## Environment
Set DB env vars (defaults point to localhost MySQL):

```powershell
$env:DB_ENGINE='django.db.backends.mysql'
$env:DB_NAME='ass3_db'
$env:DB_USER='root'
$env:DB_PASSWORD='080997'
$env:DB_HOST='localhost'
$env:DB_PORT='3306'
```

## Install deps
```powershell
pip install django>=4 djangorestframework mysqlclient
```

## Run server
```powershell
python manage.py runserver
```

## Run tests (uses live DB)
```powershell
$env:USE_LIVE_TEST_DB='1'
python manage.py test
```

Notes:
- Models are `managed=False`, so migrations are not required.
- Tests run against the live DB when `USE_LIVE_TEST_DB=1` is set.
