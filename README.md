# Smart Assistant & IoT Monitor

Sistem terintegrasi berbasis Python yang menggabungkan **AI Customer Service & Booking Servis (Telegram Bot + Web Admin Dashboard)** dengan **Virtual IoT Monitoring & AI Alert** *(Output B — dalam pengerjaan)*.

Studi kasus Output A: **Tekkom Tech Care (Servis Laptop & Rakit PC)**.

---

## Masalah yang Diselesaikan
1. **CS berulang & lambat:** Pertanyaan standar pelanggan (harga, jam buka, garansi) dijawab otomatis oleh Gemini AI berdasarkan data bisnis eksternal (`business_info.txt`).
2. **Pencatatan booking berantakan di chat:** Booking layanan memakai Telegram Inline Keyboard (0% typo, tanpa tebakan AI pada transaksi) dan tersimpan permanen di SQLite.
3. **Sinkronisasi pelanggan ↔ admin:** Admin mengelola status tiket lewat Web Dashboard (`FastAPI`), dan perubahan status langsung terbaca pelanggan melalui `/riwayat` di Telegram.

---

## Arsitektur Sistem (Output A)

```mermaid
flowchart LR
    User[Pelanggan - Telegram HP] <--> Bot[bot.py - python-telegram-bot]
    Bot <--> AI[Gemini API - Retry & Fallback]
    Bot --> Info[business_info.txt]
    Bot <--> DB[(SQLite - WAL Mode)]
    Admin[Admin - Browser] <--> Web[web_app.py - FastAPI + Jinja2]
    Web <--> DB
```

---

## Fitur Saat Ini (Output A — Selesai)
* **AI Customer Service (`bot.py`):** Menjawab pertanyaan pelanggan hanya berdasarkan `business_info.txt`, dilengkapi *auto-retry* dan *model fallback* untuk menangani error `503`.
* **Booking Servis Multi-Pilih (`/pesan`):** Menggunakan Telegram *Inline Keyboard* untuk mencegah typo dan halusinasi harga.
* **Riwayat & *Soft-Cancel* Aman (`/riwayat`):** Pelanggan hanya bisa membatalkan tiket miliknya sendiri (`WHERE id = ? AND user_id = ?`, aman dari IDOR) selama status masih `Menunggu Kedatangan`.
* **Web Dashboard Admin (`web_app.py`):** Ringkasan jumlah tiket per status + tabel manajemen status (`Menunggu Kedatangan` → `Sedang Dikerjakan` → `Siap Diambil` / `Dibatalkan`) dengan pola PRG (`303 See Other`) dan mode SQLite WAL.

## Roadmap (Output B — Berikutnya)
- [ ] Simulasi ESP32 + Sensor DHT22 di Wokwi (C++)
- [ ] Endpoint API IoT (`POST /api/sensor`) + tabel histori sensor di SQLite
- [ ] Dashboard IoT *real-time* (Chart.js)
- [ ] AI Alert otomatis ke Telegram saat suhu/kelembapan melewati ambang batas
- [ ] Autentikasi halaman admin & deploy publik

---

## Tech Stack
* **Bahasa:** Python 3.12
* **Bot & AI:** `python-telegram-bot`, `google-genai`, `python-dotenv`
* **Backend & Web:** `FastAPI`, `Uvicorn`, `Jinja2`, `python-multipart`, Tailwind CSS (CDN)
* **Database:** SQLite (`WAL` mode)

---

## Cara Menjalankan di Lokal

1. **Clone repository & masuk ke folder proyek:**
   ```bash
   git clone https://github.com/cellaroz/smart-assistant-iot.git
   cd smart-assistant-iot
   ```
2. **Buat virtual environment & install dependensi:**
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. **Siapkan environment variable:**
   Salin `.env.example` menjadi `.env`, lalu isi `TELEGRAM_BOT_TOKEN` (dari `@BotFather`) dan `GEMINI_API_KEY` (dari Google AI Studio).
4. **Jalankan Bot & Web Dashboard di 2 terminal terpisah:**
   ```bash
   # Terminal 1 (Web Dashboard -> http://127.0.0.1:8000)
   uvicorn web_app:app --reload

   # Terminal 2 (Telegram Bot)
   python bot.py
   ```

---

## Catatan Keamanan & Batasan MVP
* Versi lokal ini **belum memiliki login/autentikasi** pada Web Dashboard Admin — tidak disarankan diekspos langsung ke internet publik sebelum autentikasi dipasang.
* SQLite dipakai untuk kesederhanaan MVP lokal; modul `database.py` dipisahkan agar dapat dimigrasi ke PostgreSQL tanpa mengubah logika bot maupun endpoint web.
