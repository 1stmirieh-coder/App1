# Scout Competition Results System

A Django + PostgreSQL starter app for Scout competition scoring.

## What is included

- Assessor login
- Admin dashboard through Django Admin
- Team code based scoring, for example CB001, CGD001, JMB001
- Categories: Chipukizi, Mwamba, Jasiri, Band
- Subcategories and band-specific handling
- Activities by day: Morning Inspection, Base, Project
- Score entry with points and comments
- Duplicate score prevention per team, activity and assessor
- Dashboard and ranking pages
- Excel export with all scores, broad rankings and subcategory rankings

## Quick local setup using SQLite

This is the easiest way to test the app before connecting PostgreSQL.

```bash
cd scout_competition_full
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open:

- App: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

Demo users:

- Admin: `admin` / `admin12345`
- Assessor: `assessor` / `assessor12345`

Change these passwords before real use.

## PostgreSQL setup

Create a PostgreSQL database, then create `.env` from `.env.example`.

```bash
cp .env.example .env
```

Edit `.env`:

```env
SECRET_KEY=your-secure-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
DATABASE_URL=postgres://postgres:postgres@localhost:5432/scout_competition
```

Then run:

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

## How to use

1. Login as admin.
2. Go to `/admin/`.
3. Add or edit:
   - Competition days
   - Activities
   - Subcategories
   - Teams
   - Assessor profiles and assigned activities
4. Assessors login and enter scores using team codes.
5. View rankings from the Rankings page.
6. Export Excel from the Export Excel button.

## Suggested next improvements

- Add bulk team import from Excel
- Add score editing approval workflow
- Add activity-specific scoring rubrics
- Add printable certificates
- Add deployment files for Render or Railway
