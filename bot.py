import os
import asyncio
import database
from google import genai
from google.genai import types
from telegram.constants import ChatAction
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

# Ambil key & konfigurasi di bagian atas
load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DAFTAR_MODEL = [
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash-lite",
]

ai_client = None
if GEMINI_API_KEY and "isi_api_key" not in GEMINI_API_KEY:
    ai_client = genai.Client(api_key=GEMINI_API_KEY)

# Baca Data Bisnis
def muat_info_bisnis() -> str:
    try:
        with open("business_info.txt", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "Belum ada info bisnis."

INSTRUKSI_SISTEM = f"""
Kamu adalah customer service (CS) yang ramah, singkat, dan jelas.
Jawab pertanyaan pelanggan HANYA berdasarkan informasi bisnis berikut.
Jika pelanggan menanyakan hal yang tidak ada di data, katakan dengan sopan bahwa info tersebut belum tersedia dan arahkan untuk menghubungi admin.

DATA BISNIS:
{muat_info_bisnis()}
"""
# Tanya AI
async def tanya_ai(teks_user: str) -> str:
    error_terakhir = None
    for model_name in DAFTAR_MODEL:
        for percobaan in range(2):
            try:
                response = await ai_client.aio.models.generate_content(
                    model=model_name,
                    contents=teks_user,
                    config=types.GenerateContentConfig(
                        system_instruction=INSTRUKSI_SISTEM,
                    ),
                )
                return response.text or "Maaf, AI tidak memberikan jawaban."
            except Exception as e:
                print(f"[WARN] {model_name} (percobaan {percobaan + 1}) gagal: {e}")
                error_terakhir = e
                if "503" in str(e):
                    await asyncio.sleep(2)
                else:
                    break
    raise error_terakhir

# Fungsi saat user kirim /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    nama = update.effective_user.first_name
    await update.message.reply_text(f"Halo {nama}! Bot pertamamu sudah hidup!")

# Info toko
async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    teks = (
        "Halo! Ini bot buatan mahasiswa Teknik Komputer.\n"
        "Fokus: AI Automation & IoT Monitoring."
    )
    await update.message.reply_text(teks)

# Pesan
async def pesan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    detail = " ".join(context.args).strip()
    if not detail:
        await update.message.reply_text(
            "Format salah! Gunakan:\n/pesan <layanan yang dipesan>\n\nContoh:\n/pesan Bersihkan kipas laptop"
        )
        return

    user = update.effective_user
    order_id = database.tambah_pesanan(user.id, user.first_name, detail)
    await update.message.reply_text(
        f"Pesanan berhasil dicatat!\n"
        f"No. Pesanan: #{order_id}\n"
        f"Nama: {user.first_name}\n"
        f"Pesanan: {detail}\n"
        f"Status: Pending"
    )

# Riwayat
async def riwayat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    daftar = database.ambil_riwayat_user(user.id)

    if not daftar:
        await update.message.reply_text("Kamu belum punya riwayat pesanan.")
        return

    baris = ["Riwayat Pesanan Terakhirmu:\n"]
    for order_id, detail, status, waktu in daftar:
        baris.append(f"#{order_id} | [{status}] {detail}\n   Waktu: {waktu}")

    await update.message.reply_text("\n".join(baris))

# Fungsi saat user kirim pesan teks biasa
async def balas_pesan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    teks_user = update.message.text

    if not ai_client:
        await update.message.reply_text("GEMINI_API_KEY belum diisi dengan benar di file .env.")
        return

    # Tampilkan indikator "typing..." di Telegram
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action=ChatAction.TYPING,
    )

    try:
        jawaban = (await tanya_ai(teks_user))[:4000]
        await update.message.reply_text(jawaban)
    
    except Exception as e:
        print(f"[ERROR Gemini] Semua percobaan gagal: {e}")
        await update.message.reply_text(
            "Maaf, server AI sedang penuh. Coba kirim ulang sebentar lagi ya!"
        )
    
# Program utama untuk menyalakan bot
def main():
    if not TOKEN or "isi_token" in TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN belum diisi dengan benar di file .env!")

    database.init_db()  # <-- tambahkan baris ini supaya tabel orders dibuat otomatis!

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("info", info))
    app.add_handler(CommandHandler("pesan", pesan))
    app.add_handler(CommandHandler("riwayat", riwayat))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, balas_pesan))

    print("Bot sedang berjalan... tekan Ctrl+C untuk berhenti.")
    app.run_polling()

if __name__ == "__main__":
    main()
