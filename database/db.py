import sqlite3
from werkzeug.security import generate_password_hash

DATABASE = 'spendly.db'


def get_db():
    """Open connection to SQLite database with row_factory and foreign keys enabled."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def init_db():
    """Create database tables if they don't exist."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            description TEXT,
            created_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    conn.commit()
    conn.close()


from datetime import datetime


def seed_db():
    """Insert sample data if not already present."""
    conn = get_db()
    cursor = conn.cursor()

    # Check if users already exist
    cursor.execute('SELECT COUNT(*) FROM users')
    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    # Insert demo user
    password_hash = generate_password_hash('demo123')
    now = datetime.now().isoformat()
    cursor.execute('''
        INSERT INTO users (name, email, password_hash, created_at)
        VALUES (?, ?, ?, ?)
    ''', ('Demo User', 'demo@spendly.com', password_hash, now))

    # Get the user ID
    cursor.execute('SELECT id FROM users WHERE email = ?', ('demo@spendly.com',))
    user_id = cursor.fetchone()[0]

    # Insert 8 sample expenses across all categories
    expenses = [
        (50.00, 'Food', '2026-05-01', 'Lunch at cafe'),
        (25.50, 'Transport', '2026-05-02', 'Uber ride'),
        (120.00, 'Bills', '2026-05-03', 'Electric bill'),
        (45.00, 'Health', '2026-05-05', 'Pharmacy'),
        (35.00, 'Entertainment', '2026-05-07', 'Movie tickets'),
        (89.99, 'Shopping', '2026-05-10', 'New shoes'),
        (15.00, 'Other', '2026-05-12', 'Miscellaneous'),
        (65.00, 'Food', '2026-05-15', 'Dinner with friends'),
    ]

    cursor.executemany('''
        INSERT INTO expenses (user_id, amount, category, date, description, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', [(user_id, e[0], e[1], e[2], e[3], now) for e in expenses])

    conn.commit()
    conn.close()
