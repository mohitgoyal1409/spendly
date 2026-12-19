# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Spendly — a Flask + Jinja + SQLite expense tracker, built incrementally in numbered "steps" (see the placeholder routes in `app.py` and the stub notes in `database/db.py`). Most app features are not implemented yet; pages that exist are the landing page, terms/privacy pages, and the login/register forms.

## Running the app

On this Windows machine `python3` is a broken Microsoft Store stub — use `python` or the venv interpreter:

```bash
python app.py                  # dev server, debug mode, http://127.0.0.1:5001
venv/Scripts/python.exe app.py # same, using the project venv
```

Install deps into the venv with `venv/Scripts/python.exe -m pip install -r requirements.txt`.

## Testing

`pytest` and `pytest-flask` are in `requirements.txt`, but there are no tests, `tests/` directory, or pytest config yet. Run tests with `pytest` (or `venv/Scripts/python.exe -m pytest` for a single file: `pytest tests/test_x.py::test_name`) once they are added.

## Architecture

- **Monolith**: single `app.py` with all routes, rendering Jinja templates from `templates/` and static assets from `static/`. No blueprints, no app factory, no config object yet.
- **Template hierarchy**: all pages extend `templates/base.html`, which provides the navbar, footer, loads Google fonts + `static/css/style.css` + `static/js/main.js`, and exposes blocks `title`, `head`, `content`, `scripts`. Page-specific CSS goes in the `head` block (see `landing.html` loading `landing.css`); page-specific JS goes in the `scripts` block (see the landing page's video modal script).
- **URL references**: templates use `url_for('route_function_name')` (e.g. `url_for('landing')`, `url_for('register')`), while the footer links use raw paths `/terms` and `/privacy`. Renaming a route function breaks `url_for` calls in templates.
- **Auth forms are wired to POST** (`login.html` posts to `/login`, `register.html` posts to `/register`), but the corresponding routes in `app.py` are GET-only placeholders returning template renders. Both templates render an `error` variable if passed.
- **Placeholder routes**: `/logout`, `/profile`, `/expenses/add`, `/expenses/<int:id>/edit`, `/expenses/<int:id>/delete` return "coming in Step N" strings. These mark the roadmap — implement them in place as the steps are built.
- **Database layer**: `database/db.py` is currently a comment-only stub. Its intended contract (per its header comments): `get_db()` returns a SQLite connection with `row_factory` and foreign keys enabled, `init_db()` creates tables with `CREATE TABLE IF NOT EXISTS`, `seed_db()` inserts sample data. The DB file is `expense_tracker.db` at the repo root (gitignored).
- **Styling**: `static/css/style.css` holds CSS custom properties (`--ink`, `--paper`, `--accent`, etc.), reset, navbar/footer, and auth-page styles. `static/css/landing.css` is landing-only. Follow the existing CSS variable palette rather than hard-coding colors.
- **Branding**: product name "Spendly", currency is INR (₹), copy uses "rupee".
- **JS**: `static/js/main.js` is an empty placeholder; the only interactive JS so far is inline in `landing.html`'s `scripts` block. The landing video modal's YouTube `data-src` is a placeholder awaiting a real video ID.

## Git conventions

Recent commit history uses area-prefixed messages, e.g. `landing: add youtube modal on see how it works click`, `landing: redesign hero section to match mockup`. Follow this `area: lowercase description` style.
