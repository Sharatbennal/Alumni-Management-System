# College Alumni Management System (Web Application)

Flask + SQLite web application for managing alumni, employment, events and donations.

## Run (with venv)
    python -m venv venv
    venv\Scripts\activate          (Windows)   |   source venv/bin/activate   (Mac/Linux)
    pip install -r requirements.txt
    python app.py

Open http://127.0.0.1:5000 in your browser. The database is created automatically on first run.

## Structure
    app.py            Flask routes + database helper
    database/         schema.sql, seed.sql, views_triggers.sql, queries.sql
    templates/        HTML pages (Jinja2)
    static/style.css  Styling
