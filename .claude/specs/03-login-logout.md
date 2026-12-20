# Spec: Login and Logout

## Overview
Implement session-based authentication for Spendly so registered users can sign in with their email and password and sign out again. This step upgrades the existing `GET /login` stub into a `GET`/`POST` route that verifies credentials against the hashed password in the `users` table, stores the authenticated user's id in Flask's `session`, and updates the navbar to reflect logged-in state. The placeholder `/logout` route is implemented to clear the session. Login is the gate for all protected features that follow (profile, expenses).I am able to access /login and /register even when I am logged in. This should not happen

## Depends on
- Step 01 — Database setup (`users` table, `get_db()`)
- Step 02 — Registration (`create_user()`, hashed passwords, redirect to `/login` with a success flash)

## Routes
- `GET /login` — render the sign-in form — public (already exists as stub, upgrade it)
- `POST /login` — validate email + password, set `session["user_id"]`, redirect to `url_for("profile")` — public
- `GET /logout` — clear the session, flash a message, redirect to `url_for("landing")` — logged-in (safe no-op redirect if not logged in; replace the "coming in Step 3" placeholder)

## Database changes
No new tables or columns. The existing `users` table (id, name, email, password_hash, created_at) covers all requirements.

A new DB helper must be added to `database/db.py`:
- `get_user_by_email(email)` — parameterised `SELECT id, name, email, password_hash FROM users WHERE email = ?`, returns the `sqlite3.Row` or `None`. Opens and closes its own connection via `get_db()`.

## Templates
- **Modify**: `templates/login.html`
  - Change the form `action` to `{{ url_for('login') }}` (keep `method="POST"`)
  - Replace the `{% if error %}` block with a flashed-message block matching `register.html` so the registration success flash ("Account created. Please sign in.") and login error flashes are displayed
  - Keep all existing visual design and field names (`email`, `password`)
- **Modify**: `templates/base.html`
  - Navbar links become conditional on the session:
    - Logged out: `Sign in` (`url_for('login')`) and `Get started` (`url_for('register')`, class `nav-cta`)
    - Logged in: user's name (or `My profile` link to `url_for('profile')`) and `Log out` (`url_for('logout')`)
  - Do not change footer or other blocks
- **Modify**: `static/css/style.css` (optional, minimal)
  - Add an `.auth-success` style for success flashes using existing variables (`--accent`, `--accent-light`) — never hardcode hex values
  - Add any small style needed for the logged-in navbar link (reuse existing `.nav-links` / `.nav-cta` styles)

## Files to change
- `app.py` — import `session` from `flask` and `check_password_hash` from `werkzeug.security`; import `get_user_by_email` from `database.db`; upgrade `login()` to `GET`/`POST`; implement `logout()`
- `database/db.py` — add `get_user_by_email(email)` helper
- `templates/login.html` — form action via `url_for`, flashed messages
- `templates/base.html` — conditional navbar for logged-in vs logged-out
- `static/css/style.css` — success flash style (and any navbar tweak) using CSS variables

## Files to create
None.

## New dependencies
No new dependencies. Uses `werkzeug.security.check_password_hash` (already installed) and Flask's built-in `session`, `flash`, `redirect`, `url_for`.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only — never use f-strings or string formatting in SQL
- Passwords verified with `werkzeug.security.check_password_hash` against the stored `password_hash` — never compare plaintext
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Use `url_for()` for every internal link and redirect — never hardcode URLs
- Server-side validation on `POST /login`:
  1. Email and password must be non-empty
  2. Look up user with `get_user_by_email(email)`; verify with `check_password_hash`
  3. On failure, re-render `login.html` with a flashed error — do not redirect
- Use one generic error message ("Invalid email or password") for both unknown email and wrong password — do not reveal which field was wrong
- On success:
  - `session.clear()` then `session["user_id"] = user["id"]` (store only the id, never the password hash)
  - `flash("Signed in successfully.", "success")`
  - `redirect(url_for("profile"))`
- If an already-logged-in user visits `GET /login` or `GET /register`, redirect them to `url_for("profile")`
- `logout()`:
  - `session.clear()`
  - `flash("You have been signed out.", "success")`
  - `redirect(url_for("landing"))`
- Do not remove or alter the `/profile` placeholder route — it is Step 4
- Do not rename existing route functions (`login`, `register`, `landing`, `logout`) — templates reference them via `url_for`

## Definition of done
- [ ] `GET /login` renders the sign-in form without errors
- [ ] Registering a new account shows "Account created. Please sign in." on the login page
- [ ] Logging in with the demo user (`demo@spendly.com` / `demo123`) succeeds and redirects to `/profile`
- [ ] Logging in with a newly registered user's credentials succeeds
- [ ] Logging in with a wrong password re-renders the login form with "Invalid email or password" and does not set a session
- [ ] Logging in with an unregistered email shows the same generic error (no email-existence leak)
- [ ] Logging in with an empty email or password re-renders the form with a validation error
- [ ] After a successful login, the navbar shows the logged-in state (profile link + Log out) instead of Sign in / Get started
- [ ] Visiting `GET /login` while already logged in redirects to `/profile`
- [ ] Visiting `GET /logout` clears the session, redirects to `/`, and the navbar returns to the logged-out state
- [ ] Visiting `GET /logout` when not logged in redirects safely to `/` without error
- [ ] No plaintext password is ever stored in the session cookie or database
