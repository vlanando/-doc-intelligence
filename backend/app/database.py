import json
import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "doc_intelligence.db"

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                stored_name TEXT NOT NULL,
                file_type TEXT NOT NULL,
                size_bytes INTEGER NOT NULL,
                extracted_text TEXT NOT NULL DEFAULT '',
                extracted_data TEXT NOT NULL DEFAULT '{}',
                status TEXT NOT NULL DEFAULT 'processed',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        ''')

def save_document(item):
    with connect() as conn:
        cur = conn.execute('''
            INSERT INTO documents
            (filename, stored_name, file_type, size_bytes, extracted_text, extracted_data, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            item["filename"], item["stored_name"], item["file_type"],
            item["size_bytes"], item["extracted_text"],
            json.dumps(item.get("extracted_data", {}), ensure_ascii=False),
            item.get("status", "processed")
        ))
        return cur.lastrowid

def list_documents(query=""):
    with connect() as conn:
        if query:
            like = f"%{query}%"
            rows = conn.execute('''
                SELECT * FROM documents
                WHERE filename LIKE ? OR extracted_text LIKE ?
                ORDER BY id DESC
            ''', (like, like)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM documents ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]
