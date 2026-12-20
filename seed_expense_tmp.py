"""Temporary script: insert random dummy expenses for a user."""

import random
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from database.db import get_db

CATEGORY_RANGES = {
    "Food": (50, 800),
    "Transport": (20, 500),
    "Bills": (200, 3000),
    "Health": (100, 2000),
    "Entertainment": (100, 1500),
    "Shopping": (200, 5000),
    "Other": (50, 1000),
}

# Food most common; Health and Entertainment least common.
CATEGORY_WEIGHTS = {
    "Food": 30,
    "Transport": 20,
    "Shopping": 15,
    "Bills": 12,
    "Other": 10,
    "Entertainment": 7,
    "Health": 6,
}

DESCRIPTIONS = {
    "Food": [
        "Lunch at office canteen", "Groceries from BigBasket", "Chai and samosa at local stall",
        "Dinner at Saravana Bhavan", "Swiggy order - biryani", "Zomato order - momos",
        "Vegetables from sabzi mandi", "Milk and bread from Blinkit", "Paneer tikka at dhaba",
        "Street food - pani puri", "Domino's pizza", "South Indian thali",
    ],
    "Transport": [
        "Uber ride to office", "Ola auto fare", "Metro card recharge", "Petrol refill",
        "Diesel top-up", "IRCTC train ticket", "BMTC bus pass", "Rapido bike ride",
        "Auto rickshaw to market", "Parking charges at mall", "Toll charges on highway",
    ],
    "Bills": [
        "Electricity bill - BESCOM", "Water bill", "Airtel broadband bill", "Jio mobile recharge",
        "Gas cylinder booking", "DTH recharge - Tata Sky", "Society maintenance charges",
        "Piped gas bill", "Postpaid phone bill", "Apartment parking fee",
    ],
    "Health": [
        "Pharmacy - medicines", "Doctor consultation fee", "Apollo lab tests",
        "Dentist appointment", "Yoga class membership", "Gym monthly fee",
        "Spectacles from Lenskart", "Vitamin supplements", "Physiotherapy session",
    ],
    "Entertainment": [
        "PVR movie tickets", "Netflix subscription", "Spotify premium", "BookMyShow event",
        "Concert tickets", "Amusement park entry", "Cricket match tickets",
        "Weekend outing at mall", "Gaming credits", "Stand-up comedy show",
    ],
    "Shopping": [
        "Myntra order - clothes", "Flipkart electronics", "Amazon purchase - kitchenware",
        "Fabindia kurta", "Footwear from Bata", "Gift from Lifestyle",
        "Home decor from Pepperfry", "Books from Crossword", "Diwali shopping",
        "Grocery order from DMart",
    ],
    "Other": [
        "Temple donation", "Newspaper subscription", "Photocopy and printing",
        "Courier charges", "Tailor stitching charges", "Haircut at salon",
        "Wedding gift", "Miscellaneous household items", "Car wash",
        "Mobile screen guard",
    ],
}


def months_ago(d: date, months: int) -> date:
    """Return the date `months` calendar months before d (clamped to month end)."""
    month_index = d.year * 12 + (d.month - 1) - months
    year, month = divmod(month_index, 12)
    month += 1
    for day in (d.day, 30, 29, 28):
        try:
            return date(year, month, day)
        except ValueError:
            continue
    raise ValueError("could not compute date")


def main():
    if len(sys.argv) != 4:
        print("Usage: seed_expense_tmp.py <user_id> <count> <months>")
        sys.exit(1)

    try:
        user_id, count, months = (int(arg) for arg in sys.argv[1:4])
    except ValueError:
        print("Usage: seed_expense_tmp.py <user_id> <count> <months>")
        sys.exit(1)

    if user_id < 1 or count < 1 or months < 1:
        print("Usage: seed_expense_tmp.py <user_id> <count> <months>")
        sys.exit(1)

    conn = get_db()
    try:
        user = conn.execute("SELECT id, name FROM users WHERE id = ?", (user_id,)).fetchone()
        if user is None:
            print(f"No user found with id {user_id}.")
            sys.exit(1)

        today = date.today()
        start_date = months_ago(today, months)
        span_days = (today - start_date).days

        categories = list(CATEGORY_WEIGHTS.keys())
        weights = [CATEGORY_WEIGHTS[c] for c in categories]

        rows = []
        for _ in range(count):
            category = random.choices(categories, weights=weights, k=1)[0]
            low, high = CATEGORY_RANGES[category]
            amount = round(random.uniform(low, high), 2)
            expense_date = (start_date + timedelta(days=random.randint(0, span_days))).isoformat()
            description = random.choice(DESCRIPTIONS[category])
            rows.append((user_id, amount, category, expense_date, description))

        inserted_ids = []
        try:
            for row in rows:
                cur = conn.execute(
                    "INSERT INTO expenses (user_id, amount, category, date, description) "
                    "VALUES (?, ?, ?, ?, ?)",
                    row,
                )
                inserted_ids.append(cur.lastrowid)
            conn.commit()
        except Exception:
            conn.rollback()
            raise

        dates = [row[3] for row in rows]
        print(f"Inserted {len(inserted_ids)} expenses for user {user_id} ({user['name']}).")
        print(f"Date range: {min(dates)} to {max(dates)}")
        print("Sample of 5 inserted records:")
        sample = [
            conn.execute(
                "SELECT id, amount, category, date, description FROM expenses WHERE id = ?",
                (expense_id,),
            ).fetchone()
            for expense_id in inserted_ids[:5]
        ]
        for rec in sample:
            print(
                f"  id={rec['id']}  amount={rec['amount']:.2f}  category={rec['category']}  "
                f"date={rec['date']}  description={rec['description']}"
            )
    finally:
        conn.close()


if __name__ == "__main__":
    main()
