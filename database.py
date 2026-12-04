import os
import sqlite3
from datetime import datetime

DB_NAME = os.path.join(os.path.dirname(__file__), "business_assistant.db")

def init_db():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            interest TEXT,
            message TEXT,
            lead_score TEXT,
            ai_summary TEXT,
            email_status TEXT,
            follow_up_status TEXT DEFAULT 'Pending',
            created_at TEXT
        )
    """)
    try:
        cursor.execute("ALTER TABLE leads ADD COLUMN follow_up_status TEXT DEFAULT 'Pending'")
    except sqlite3.OperationalError:
        pass
    conn.commit()
    conn.close()

def insert_lead(name, email, phone, interest, message, lead_score, ai_summary, email_status):
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    cursor = conn.cursor()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO leads (name, email, phone, interest, message, lead_score, ai_summary, email_status, follow_up_status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Pending', ?)
    """, (name, email, phone, interest, message, lead_score, ai_summary, email_status, created_at))
    conn.commit()
    conn.close()

def fetch_all_leads():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, name, email, phone, interest, message, lead_score, ai_summary, email_status, follow_up_status, created_at
        FROM leads ORDER BY id DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows

def update_follow_up_status(lead_id, new_status):
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("UPDATE leads SET follow_up_status = ? WHERE id = ?", (new_status, lead_id))
    conn.commit()
    conn.close()

def delete_lead_by_id(lead_id):
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM leads WHERE id = ?", (lead_id,))
    conn.commit()
    conn.close()