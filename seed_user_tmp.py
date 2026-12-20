"""Temporary script: insert one random dummy Indian user into the users table."""

import random
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from werkzeug.security import generate_password_hash

from database.db import get_db

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Krishna",
    "Ishaan", "Rohan", "Rahul", "Rajesh", "Amit", "Sanjay", "Vikram", "Ananya",
    "Diya", "Aadhya", "Saanvi", "Pari", "Priya", "Neha", "Pooja", "Kavya",
    "Meera", "Sneha", "Deepika", "Anjali", "Ritu", "Shreya", "Nikhil", "Karan",
    "Manish", "Suresh", "Ramesh", "Prakash", "Sunita", "Geeta", "Lakshmi", "Radha",
    "Farhan", "Zoya", "Imran", "Ayesha", "Rehan", "Nazia", "Tenzin", "Dolma",
    "Bikash", "Rupa", "Gurpreet", "Simran", "Manpreet", "Harjeet", "Aniket", "Siddharth",
]
LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Agarwal", "Bansal", "Mittal", "Jain", "Saxena",
    "Singh", "Yadav", "Chauhan", "Rathore", "Rajput", "Patel", "Shah", "Mehta",
    "Desai", "Joshi", "Kulkarni", "Deshmukh", "Patil", "Jadhav", "Naik",
    "Reddy", "Rao", "Naidu", "Iyer", "Iyengar", "Nair", "Menon", "Pillai",
    "Chatterjee", "Banerjee", "Mukherjee", "Ghosh", "Das", "Dutta", "Sen", "Bose",
    "Khan", "Ansari", "Sheikh", "Qureshi", "Mirza", "Shaikh", "Gill", "Sandhu",
    "Kaur", "Bhatia", "Arora", "Kapoor", "Khanna", "Malhotra", "Chopra", "Sethi",
]
EMAIL_DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "rediffmail.com"]


def main():
    conn = get_db()
    try:
        while True:
            first = random.choice(FIRST_NAMES)
            last = random.choice(LAST_NAMES)
            name = f"{first} {last}"
            suffix = random.randint(10, 999)
            email = f"{first.lower()}.{last.lower()}{suffix}@{random.choice(EMAIL_DOMAINS)}"
            exists = conn.execute(
                "SELECT 1 FROM users WHERE email = ?", (email,)
            ).fetchone()
            if not exists:
                break

        password_hash = generate_password_hash("password123")
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cur = conn.execute(
            "INSERT INTO users (name, email, password_hash, created_at) "
            "VALUES (?, ?, ?, ?)",
            (name, email, password_hash, created_at),
        )
        conn.commit()

        print(f"id:    {cur.lastrowid}")
        print(f"name:  {name}")
        print(f"email: {email}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
