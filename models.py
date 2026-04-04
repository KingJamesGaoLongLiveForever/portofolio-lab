import sqlite3
import os
from datetime import datetime
import bcrypt


def _connect(db_path):
    """Open a connection that returns rows as dicts instead of tuples."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


# NOTE: 'cash_balance' property defined as REAL 
# TODO: to prevent floating point errors, always round to 2 decimal places
def init_db(db_path):
    """Create the users table if it doesn't already exist."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = _connect(db_path)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            username       TEXT    UNIQUE NOT NULL,
            email          TEXT    UNIQUE NOT NULL,
            password_hash  TEXT    NOT NULL,
            role           TEXT    DEFAULT 'user',
            is_active      INTEGER DEFAULT 1,
            cash_balance   REAL    DEFAULT 1000000.00,
            created_at     TEXT    DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.executescript('''
        CREATE TABLE IF NOT EXISTS transactions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            ticker      TEXT    NOT NULL,
            shares      INTEGER NOT NULL,
            price       REAL    NOT NULL,
            action      TEXT    CHECK(action IN ('buy', 'sell')),
            timestamp   TEXT    DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );

        CREATE TABLE IF NOT EXISTS holdings (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            ticker      TEXT    NOT NULL,
            share_count INTEGER DEFAULT 0,
            UNIQUE(user_id, ticker),
            FOREIGN KEY (user_id) REFERENCES users (id)
        );

        CREATE TABLE IF NOT EXISTS stock_prices (
            ticker       TEXT PRIMARY KEY,
            price        REAL NOT NULL,
            last_updated TEXT DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    conn.commit()
    conn.close()


def get_user_by_id(db_path, user_id):
    conn = _connect(db_path)
    row = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_username(db_path, username):
    conn = _connect(db_path)
    row = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_email(db_path, email):
    conn = _connect(db_path)
    row = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    conn.close()
    return dict(row) if row else None


def create_user(db_path, username, email, password):
    """Hash the password with bcrypt and insert a new user row."""
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    conn = _connect(db_path)
    conn.execute(
        'INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
        (username, email, hashed),
    )
    conn.commit()
    conn.close()


def check_password(stored_hash, password):
    """Return True if the plaintext password matches the stored bcrypt hash."""
    return bcrypt.checkpw(password.encode('utf-8'), stored_hash.encode('utf-8'))
