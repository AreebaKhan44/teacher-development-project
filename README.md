# TDPMS
## Windows setup (PowerShell; Python 3.12+, PostgreSQL 15+)
    psql -U postgres -c "CREATE USER tdpms WITH PASSWORD 'tdpms' CREATEDB;"
    psql -U postgres -c "CREATE DATABASE tdpms OWNER tdpms;"
    py -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    copy .env.example .env    # then edit SECRET_KEY and the password
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py test
    python manage.py runserver
Admin: /admin/ (super admin). API docs: /api/docs/. API login: /api-auth/login/
The example password is for local use only. Linux production steps are pending (Phase 6).
