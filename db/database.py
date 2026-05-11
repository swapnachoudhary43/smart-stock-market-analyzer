"""
db/database.py
──────────────
SQLite3 database setup & all query helpers.
Tables:
  • users          — login credentials
  • search_history — stocks the user looked up
  • portfolio      — user's personal stock holdings
  • watchlist      — stocks user wants to watch
"""

import sqlite3
import hashlib
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "stock_analyzer.db")

# ─────────────────────────────────────────────────────────
#  INIT — create all tables if they don't exist
# ─────────────────────────────────────────────────────────
def init_db():
    conn = _connect()
    c = conn.cursor()

    c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT    UNIQUE NOT NULL,
            password    TEXT    NOT NULL,
            email       TEXT,
            created_at  TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS search_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT    NOT NULL,
            symbol      TEXT    NOT NULL,
            company     TEXT,
            searched_at TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS portfolio (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT    NOT NULL,
            symbol      TEXT    NOT NULL,
            company     TEXT,
            shares      REAL    NOT NULL,
            buy_price   REAL    NOT NULL,
            added_at    TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS watchlist (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT    NOT NULL,
            symbol      TEXT    NOT NULL,
            company     TEXT,
            added_at    TEXT    DEFAULT (datetime('now'))
        );
    """)
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────
def _connect():
    return sqlite3.connect(DB_PATH)

def _hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


# ── USER ─────────────────────────────────────────────────
def register_user(username, password, email=""):
    try:
        conn = _connect()
        conn.execute(
            "INSERT INTO users (username, password, email) VALUES (?,?,?)",
            (username, _hash(password), email)
        )
        conn.commit()
        conn.close()
        return True, "Account created successfully!"
    except sqlite3.IntegrityError:
        return False, "Username already exists."
    except Exception as e:
        return False, str(e)

def login_user(username, password):
    conn = _connect()
    row = conn.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, _hash(password))
    ).fetchone()
    conn.close()
    return row is not None


# ── SEARCH HISTORY ────────────────────────────────────────
def add_search(username, symbol, company):
    conn = _connect()
    conn.execute(
        "INSERT INTO search_history (username, symbol, company) VALUES (?,?,?)",
        (username, symbol.upper(), company)
    )
    conn.commit()
    conn.close()

def get_search_history(username, limit=20):
    conn = _connect()
    rows = conn.execute(
        "SELECT symbol, company, searched_at FROM search_history "
        "WHERE username=? ORDER BY searched_at DESC LIMIT ?",
        (username, limit)
    ).fetchall()
    conn.close()
    return rows

def clear_search_history(username):
    conn = _connect()
    conn.execute("DELETE FROM search_history WHERE username=?", (username,))
    conn.commit()
    conn.close()


# ── PORTFOLIO ─────────────────────────────────────────────
def add_to_portfolio(username, symbol, company, shares, buy_price):
    conn = _connect()
    conn.execute(
        "INSERT INTO portfolio (username, symbol, company, shares, buy_price) VALUES (?,?,?,?,?)",
        (username, symbol.upper(), company, shares, buy_price)
    )
    conn.commit()
    conn.close()

def get_portfolio(username):
    conn = _connect()
    rows = conn.execute(
        "SELECT id, symbol, company, shares, buy_price, added_at "
        "FROM portfolio WHERE username=? ORDER BY added_at DESC",
        (username,)
    ).fetchall()
    conn.close()
    return rows

def delete_portfolio_item(item_id):
    conn = _connect()
    conn.execute("DELETE FROM portfolio WHERE id=?", (item_id,))
    conn.commit()
    conn.close()


# ── WATCHLIST ─────────────────────────────────────────────
def add_to_watchlist(username, symbol, company):
    conn = _connect()
    # avoid duplicates
    exists = conn.execute(
        "SELECT 1 FROM watchlist WHERE username=? AND symbol=?",
        (username, symbol.upper())
    ).fetchone()
    if not exists:
        conn.execute(
            "INSERT INTO watchlist (username, symbol, company) VALUES (?,?,?)",
            (username, symbol.upper(), company)
        )
        conn.commit()
    conn.close()

def get_watchlist(username):
    conn = _connect()
    rows = conn.execute(
        "SELECT id, symbol, company, added_at FROM watchlist WHERE username=? ORDER BY added_at DESC",
        (username,)
    ).fetchall()
    conn.close()
    return rows

def delete_watchlist_item(item_id):
    conn = _connect()
    conn.execute("DELETE FROM watchlist WHERE id=?", (item_id,))
    conn.commit()
    conn.close()