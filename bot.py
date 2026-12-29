import os
from google import genai
from telegram.constants import ChatAction
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

# Ambil key & konfigurasi di bagian atas
load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.5-flash"

ai_client = None
if GEMINI_API_KEY and "isi_api_key" not in GEMINI_API_KEY:
    ai_client = genai.Client(api_key=GEMINI_API_KEY)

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
        response = await ai_client.aio.models.generate_content(
            model=MODEL_NAME,
            contents=teks_user,
        )
        jawaban = (response.text or "Maaf, AI tidak memberikan jawaban.")[:4000]
        await update.message.reply_text(jawaban)
    except Exception as e:
        print(f"[ERROR Gemini] {e}")
        await update.message.reply_text(
            "Maaf, AI sedang gangguan/sibuk. Coba kirim ulang sebentar lagi ya!"
        )
# Program utama untuk menyalakan bot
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
