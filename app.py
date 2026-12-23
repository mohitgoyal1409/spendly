import sqlite3
from datetime import date, datetime

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from database.db import create_user, get_db, get_user_by_email, get_user_by_id, init_db, seed_db

app = Flask(__name__)
app.secret_key = "spendly-dev-secret-key"

with app.app_context():
    init_db()
    seed_db()


# ------------------------------------------------------------------ #
# Profile formatting helpers                                           #
# ------------------------------------------------------------------ #

def format_inr(amount):
    return f"₹{amount:,.2f}"


def format_expense_date(iso_date):
    return datetime.strptime(iso_date, "%Y-%m-%d").strftime("%d %b %Y")


def category_slug(category):
    return category.strip().lower().replace(" ", "-")


def format_member_since(created_at):
    parsed = datetime.strptime(created_at[:10], "%Y-%m-%d")
    return parsed.strftime("%B %Y")


def initials_for(name):
    parts = [part for part in name.split() if part]
    if len(parts) >= 2:
        return (parts[0][0] + parts[1][0]).upper()
    if parts:
        return parts[0][:2].upper()
    return "?"


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("landing"))

    if request.method == "GET":
        return render_template("register.html")

    if request.method != "POST":
        abort(405)

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    if not name or not email or not password or not confirm_password:
        flash("All fields are required.")
        return render_template("register.html")

    if password != confirm_password:
        flash("Passwords do not match")
        return render_template("register.html")

    try:
        create_user(name, email, password)
    except sqlite3.IntegrityError:
        flash("Email already registered")
        return render_template("register.html")

    flash("Account created. Please sign in.", "success")
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("landing"))

    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    if not email or not password:
        flash("Email and password are required.")
        return render_template("login.html")

    user = get_user_by_email(email)
    if user is None or not check_password_hash(user["password_hash"], password):
        flash("Invalid email or password")
        return render_template("login.html")

    session.clear()
    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    flash("Signed in successfully.", "success")
    return redirect(url_for("profile"))


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("landing"))


# ------------------------------------------------------------------ #
# Profile sections                                                     #
# ------------------------------------------------------------------ #

def build_profile_user(user_row):
    return {
        "name": user_row["name"],
        "email": user_row["email"],
        "member_since": format_member_since(user_row["created_at"]),
        "initials": initials_for(user_row["name"]),
    }


def profile_transactions(user_id):
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT date, description, category, amount FROM expenses "
            "WHERE user_id = ? ORDER BY date DESC, id DESC",
            (user_id,),
        ).fetchall()
        return [
            {
                "date": format_expense_date(row["date"]),
                "description": row["description"] or "—",
                "category": row["category"],
                "category_slug": category_slug(row["category"]),
                "amount": format_inr(row["amount"]),
            }
            for row in rows
        ]
    finally:
        conn.close()


def profile_stats(user_id):
    conn = get_db()
    try:
        total = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE user_id = ?",
            (user_id,),
        ).fetchone()[0]

        current_month = date.today().strftime("%Y-%m")
        count = conn.execute(
            "SELECT COUNT(*) FROM expenses WHERE user_id = ? AND strftime('%Y-%m', date) = ?",
            (user_id, current_month),
        ).fetchone()[0]

        top_row = conn.execute(
            "SELECT category, SUM(amount) AS total FROM expenses WHERE user_id = ? "
            "GROUP BY category ORDER BY total DESC, category ASC LIMIT 1",
            (user_id,),
        ).fetchone()
    finally:
        conn.close()

    if top_row is not None:
        top_category = top_row["category"]
        top_note = format_inr(top_row["total"])
    else:
        top_category = "—"
        top_note = "No expenses yet"

    return [
        {"label": "Total spent", "value": format_inr(total), "note": "All time"},
        {"label": "Transactions", "value": str(count), "note": "This month"},
        {"label": "Top category", "value": top_category, "note": top_note},
    ]


def profile_categories(user_id):
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT category, SUM(amount) AS total FROM expenses "
            "WHERE user_id = ? GROUP BY category ORDER BY total DESC, category ASC",
            (user_id,),
        ).fetchall()
    finally:
        conn.close()

    if not rows:
        return []

    totals = [(row["category"], row["total"]) for row in rows]
    grand_total = sum(total for _, total in totals)
    max_total = max(total for _, total in totals)

    categories = []
    for category, total in totals:
        slug = category_slug(category)
        categories.append({
            "name": category,
            "slug": slug,
            "amount": format_inr(total),
            "share": round(total / grand_total * 100, 1),
            "bar_width": round(total / max_total * 100, 1),
            "bar_class": slug,
        })
    return categories


@app.route("/profile")
def profile():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    user_row = get_user_by_id(user_id)
    if user_row is None:
        session.clear()
        return redirect(url_for("login"))

    return render_template(
        "profile.html",
        user=build_profile_user(user_row),
        stats=profile_stats(user_id),
        transactions=profile_transactions(user_id),
        categories=profile_categories(user_id),
    )


@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


if __name__ == "__main__":
    app.run(debug=True, port=5001)
