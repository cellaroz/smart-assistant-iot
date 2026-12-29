import sqlite3
from datetime import datetime

DB_PATH = "smart_assistant.db"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                nama TEXT NOT NULL,
                pesanan TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                waktu TEXT NOT NULL
            )
        """)

def tambah_pesanan(user_id: int, nama: str, pesanan: str) -> int:
    waktu_sekarang = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "INSERT INTO orders (user_id, nama, pesanan, status, waktu) VALUES (?, ?, ?, 'Pending', ?)",
            (user_id, nama, pesanan, waktu_sekarang),
        )
        return cursor.lastrowid

def ambil_riwayat_user(user_id: int, limit: int = 5):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT id, pesanan, status, waktu FROM orders WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        )
        return cursor.fetchall()