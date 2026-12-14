import sqlite3
import os

def connect():
    conn = sqlite3.connect(os.environ.get("DB_PATH", "leads.db"), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = connect()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS leads (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            name           TEXT NOT NULL,
            message        TEXT NOT NULL,
            classification TEXT NOT NULL,
            status         TEXT NOT NULL DEFAULT 'new'
        )
        """
    )
    conn.commit()
    conn.close()
