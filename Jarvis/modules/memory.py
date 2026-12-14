import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "memory.db")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS memories (key TEXT PRIMARY KEY, value TEXT)")
    conn.commit()
    conn.close()


def save_memory(key, value):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("REPLACE INTO memories (key, value) VALUES (?, ?)", (key, value))
    conn.commit()
    conn.close()


def load_memory(key):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT value FROM memories WHERE key = ?", (key,)).fetchone()
    conn.close()
    return row[0] if row else None
