import sqlite3

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from database.db import create_user, get_db, get_user_by_email, init_db, seed_db

app = Flask(__name__)
app.secret_key = "spendly-dev-secret-key"

with app.app_context():
    init_db()
    seed_db()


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


PROFILE_USER = {
    "name": "Demo User",
    "email": "demo@spendly.com",
    "member_since": "December 2026",
    "initials": "DU",
}

PROFILE_STATS = [
    {"label": "Total spent", "value": "₹4,448.50", "note": "All time"},
    {"label": "Transactions", "value": "8", "note": "This month"},
    {"label": "Top category", "value": "Bills", "note": "₹1,500.00"},
]

PROFILE_TRANSACTIONS = [
    {"date": "18 Dec 2026", "description": "Groceries", "category": "Food",
     "category_slug": "food", "amount": "₹450.00"},
    {"date": "15 Dec 2026", "description": "Metro card recharge", "category": "Transport",
     "category_slug": "transport", "amount": "₹120.50"},
    {"date": "12 Dec 2026", "description": "Electricity bill", "category": "Bills",
     "category_slug": "bills", "amount": "₹1,500.00"},
    {"date": "09 Dec 2026", "description": "Running shoes", "category": "Shopping",
     "category_slug": "shopping", "amount": "₹899.00"},
    {"date": "06 Dec 2026", "description": "Movie tickets", "category": "Entertainment",
     "category_slug": "entertainment", "amount": "₹299.00"},
    {"date": "03 Dec 2026", "description": "Dinner with friends", "category": "Food",
     "category_slug": "food", "amount": "₹650.00"},
    {"date": "02 Dec 2026", "description": "Pharmacy", "category": "Health",
     "category_slug": "health", "amount": "₹320.00"},
    {"date": "01 Dec 2026", "description": "Miscellaneous", "category": "Other",
     "category_slug": "other", "amount": "₹210.00"},
]

PROFILE_CATEGORIES = [
    {"name": "Bills", "slug": "bills", "amount": "₹1,500.00",
     "share": 33.7, "bar_class": "bills"},
    {"name": "Food", "slug": "food", "amount": "₹1,100.00",
     "share": 24.7, "bar_class": "food"},
    {"name": "Shopping", "slug": "shopping", "amount": "₹899.00",
     "share": 20.2, "bar_class": "shopping"},
    {"name": "Health", "slug": "health", "amount": "₹320.00",
     "share": 7.2, "bar_class": "health"},
    {"name": "Entertainment", "slug": "entertainment", "amount": "₹299.00",
     "share": 6.7, "bar_class": "entertainment"},
    {"name": "Other", "slug": "other", "amount": "₹210.00",
     "share": 4.7, "bar_class": "other"},
    {"name": "Transport", "slug": "transport", "amount": "₹120.50",
     "share": 2.7, "bar_class": "transport"},
]


@app.route("/profile")
def profile():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    return render_template(
        "profile.html",
        user=PROFILE_USER,
        stats=PROFILE_STATS,
        transactions=PROFILE_TRANSACTIONS,
        categories=PROFILE_CATEGORIES,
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
