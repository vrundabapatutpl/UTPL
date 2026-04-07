# Unitech Texmech Application Setup Guide

## Requirements
- Python 3.9+
- PostgreSQL (Neon or local) for production / SQLite is configured for local dev by default.
- WeasyPrint dependencies (cairo, pango, libffi) installed on your OS if you want PDF printing to work natively. On MacOS you can typically do:
  ```bash
  brew install weasyprint
  ```

## Running Locally

1. **Activate the virtual environment**
   ```bash
   source ../venv/bin/activate
   ```
   (Assuming you are in the `unitech_texmech` directory)

2. **Run Migrations & Seed DB**
   Django SQLite database is already configured. 
   ```bash
   python manage.py migrate
   ```

3. **Login Credentials**
   A default system admin user has been created:
   - **Email:** `admin@unitech.com`
   - **Password:** `admin123`

4. **Start Server**
   ```bash
   python manage.py runserver
   ```
   Open http://127.0.0.1:8000 in your browser.

## Deploying to Production

When deploying (e.g. to Heroku, Render, or Railway), you must set the following environment variables:

- `DATABASE_URL`: Set this to your Neon PostgreSQL connection string. `dj-database-url` will automatically parse it and override the local SQLite.
- `SECRET_KEY`: Set a secure secret key for Django.
- `DEBUG`: Set to `False`.

Whitenoise is configured, so standard `python manage.py collectstatic` will bundle all CSS assets for production serving automatically.
