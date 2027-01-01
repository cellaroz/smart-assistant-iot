import sqlite3
from datetime import datetime

DB_PATH = "smart_assistant.db"

STATUS_VALID = (
    "Menunggu Kedatangan",
    "Sedang Dikerjakan",
    "Siap Diambil",
    "Dibatalkan",
)

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                nama TEXT NOT NULL,
                pesanan TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Menunggu Kedatangan',
                waktu TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sensor_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                temperature REAL NOT NULL,
                humidity REAL NOT NULL,
                waktu TEXT NOT NULL
            )
        """)

def tambah_pesanan(user_id: int, nama: str, pesanan: str) -> int:
    waktu_sekarang = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "INSERT INTO orders (user_id, nama, pesanan, status, waktu) VALUES (?, ?, ?, 'Menunggu Kedatangan', ?)",
            (user_id, nama, pesanan, waktu_sekarang),
        )
        return cursor.lastrowid

def batalkan_pesanan(order_id: int, user_id: int) -> bool:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "UPDATE orders SET status = 'Dibatalkan' WHERE id = ? AND user_id = ? AND status = 'Menunggu Kedatangan'",
            (order_id, user_id),
        )
        return cursor.rowcount > 0

def ambil_riwayat_user(user_id: int, limit: int = 5):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT id, pesanan, status, waktu FROM orders WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        )
        return cursor.fetchall()
    
def ambil_semua_pesanan():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            "SELECT id, user_id, nama, pesanan, status, waktu FROM orders ORDER BY id DESC"
        )
        return [dict(row) for row in cursor.fetchall()]

def ubah_status_pesanan(order_id: int, status_baru: str) -> bool:
    if status_baru not in STATUS_VALID:
        return False
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "UPDATE orders SET status = ? WHERE id = ?",
            (status_baru, order_id),
        )
        return cursor.rowcount > 0

def simpan_data_sensor(device_id: str, temperature: float, humidity: float) -> int:
    waktu_sekarang = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "INSERT INTO sensor_readings (device_id, temperature, humidity, waktu) VALUES (?, ?, ?, ?)",
            (device_id, temperature, humidity, waktu_sekarang),
        )
        return cursor.lastrowid

def ambil_data_sensor_terbaru(limit: int = 20):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            "SELECT id, device_id, temperature, humidity, waktu FROM sensor_readings ORDER BY id DESC LIMIT ?",
            (limit,),
        )
        return [dict(row) for row in cursor.fetchall()]