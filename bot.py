import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

# 1. Ambil token rahasia dari file .env
load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# 2. Fungsi saat user kirim /start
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

# 3. Fungsi saat user kirim pesan teks biasa
async def balas_pesan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    teks_user = update.message.text
    await update.message.reply_text(f"Kamu barusan bilang: {teks_user}")

# 4. Program utama untuk menyalakan bot
def main():
    if not TOKEN or "isi_token" in TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN belum diisi dengan benar di file .env!")

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("info", info))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, balas_pesan))

    print("Bot sedang berjalan... tekan Ctrl+C untuk berhenti.")
    app.run_polling()

if __name__ == "__main__":
    main()
