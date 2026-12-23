"""Seed 3 expenses for user 3 spread across the past 6 months."""

import random
from datetime import date, timedelta

from database.db import get_db

user_id, count, months = 3, 3, 6


def main():
    conn = get_db()
    try:
        user = conn.execute(
            "SELECT id, name, email FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if user is None:
            print(f"No user found with id {user_id}.")
            raise SystemExit(1)
        print(f"user: id={user['id']} name={user['name']} email={user['email']}")

        cats = [
            ("Food", 40, 50, 800, [
                "Lunch at dhaba", "Groceries from BigBasket", "Chai and samosa",
                "Dinner with family", "Swiggy order",
            ]),
            ("Transport", 20, 20, 500, [
                "Ola cab ride", "Metro card recharge", "Petrol top-up",
                "Auto rickshaw fare",
            ]),
            ("Bills", 15, 200, 3000, [
                "Electricity bill", "Mobile recharge", "Broadband bill",
                "Gas cylinder booking",
            ]),
            ("Health", 5, 100, 2000, [
                "Pharmacy medicines", "Doctor consultation", "Lab test",
            ]),
            ("Entertainment", 5, 100, 1500, [
                "Movie tickets", "Spotify subscription", "Book from Amazon",
            ]),
            ("Shopping", 10, 200, 5000, [
                "Running shoes", "Kurta from Myntra", "Headphones", "Diwali gifts",
            ]),
            ("Other", 5, 50, 1000, [
                "Gift for friend", "Stationery", "Miscellaneous",
            ]),
        ]
        chosen = random.choices(cats, weights=[c[1] for c in cats], k=count)

        today = date.today()
        y, m = today.year, today.month - months
        while m <= 0:
            m += 12
            y -= 1
        earliest = date(y, m, 1)
        span = (today - earliest).days

        rows = [
            (
                user_id,
                round(random.uniform(lo, hi), 2),
                name,
                (earliest + timedelta(days=random.randint(0, span))).isoformat(),
                random.choice(descs),
            )
            for name, _, lo, hi, descs in chosen
        ]

        try:
            conn.executemany(
                "INSERT INTO expenses (user_id, amount, category, date, description) "
                "VALUES (?, ?, ?, ?, ?)",
                rows,
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise

        dates = sorted(r[3] for r in rows)
        print(f"inserted: {len(rows)}")
        print(f"date range: {dates[0]} to {dates[-1]}")
        print("sample:")
        for r in conn.execute(
            "SELECT id, amount, category, date, description FROM expenses "
            "WHERE user_id = ? ORDER BY id DESC LIMIT 5",
            (user_id,),
        ).fetchall():
            print(
                f"  id={r['id']} date={r['date']} category={r['category']} "
                f"amount=Rs {r['amount']:.2f} desc={r['description']}"
            )
    finally:
        conn.close()


if __name__ == "__main__":
    main()
