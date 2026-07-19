import sqlite3
import os
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "spendly.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            description TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


def seed_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as count FROM users")
    count = cursor.fetchone()["count"]

    if count > 0:
        conn.close()
        return

    # Insert demo user
    password_hash = generate_password_hash("demo123")
    cursor.execute("""
        INSERT INTO users (name, email, password_hash)
        VALUES (?, ?, ?)
    """, ("Demo User", "demo@spendly.com", password_hash))

    user_id = cursor.lastrowid

    # Insert 8 sample expenses
    categories = ["Food", "Transport", "Bills", "Health", "Entertainment", "Shopping", "Other", "Food"]
    amounts = [45.50, 12.00, 125.00, 35.99, 25.00, 89.99, 15.50, 32.75]
    descriptions = [
        "Lunch at cafe",
        "Bus pass",
        "Electricity bill",
        "Doctor visit",
        "Movie tickets",
        "Groceries",
        "Coffee",
        "Dinner"
    ]

    today = datetime.now()
    for i, (category, amount, desc) in enumerate(zip(categories, amounts, descriptions)):
        # Spread dates across the current month (roughly)
        days_offset = (i % 28) + 1
        expense_date = (today - timedelta(days=days_offset)).strftime("%Y-%m-%d")

        cursor.execute("""
            INSERT INTO expenses (user_id, amount, category, date, description)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, amount, category, expense_date, desc))

    conn.commit()
    conn.close()
