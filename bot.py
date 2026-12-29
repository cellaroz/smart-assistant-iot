import os
import asyncio
import database
from google import genai
from google.genai import types
from telegram.constants import ChatAction
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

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

# Instruksi Sistem
INSTRUKSI_SISTEM = f"""
Kamu adalah customer service (CS) yang ramah, singkat, dan jelas.
Jawab pertanyaan pelanggan HANYA berdasarkan informasi bisnis berikut.
Jika pelanggan menanyakan hal yang tidak ada di data, katakan dengan sopan bahwa info tersebut belum tersedia dan arahkan untuk menghubungi admin.

DATA BISNIS:
{muat_info_bisnis()}
"""
# Daftar Layanan
DAFTAR_LAYANAN = {
    "install": "Install Ulang Windows + Driver (Rp75.000)",
    "kipas": "Pembersihan Kipas & Ganti Thermal Paste (Rp100.000)",
    "upgrade": "Upgrade SSD / RAM (Rp50.000)",
    "cek": "Cek Kerusakan / Diagnosa Awal (Gratis)",
}

# Buat Keyboard
def buat_keyboard(keranjang: set) -> InlineKeyboardMarkup:
    tombol = []
    for kode, label in DAFTAR_LAYANAN.items():
        tanda = "[v] " if kode in keranjang else ""
        tombol.append([InlineKeyboardButton(f"{tanda}{label}", callback_data=f"toggle:{kode}")])

    tombol.append([
        InlineKeyboardButton("Konfirmasi Booking", callback_data="konfirmasi"),
        InlineKeyboardButton("Batal", callback_data="batal"),
    ])
    return InlineKeyboardMarkup(tombol)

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
    context.user_data["keranjang"] = set()
    await update.message.reply_text(
        "Pilih 1 atau lebih layanan di bawah, lalu klik Konfirmasi Pesanan:",
        reply_markup=buat_keyboard(context.user_data["keranjang"]),
    )

# Tombol Pesan
async def handle_tombol_pesan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    keranjang = context.user_data.setdefault("keranjang", set())

    if data.startswith("toggle:"):
        await query.answer()
        kode = data.split(":", 1)[1]
        if kode in keranjang:
            keranjang.remove(kode)
        else:
            keranjang.add(kode)
        await query.edit_message_reply_markup(reply_markup=buat_keyboard(keranjang))

    elif data == "batal":
        await query.answer()
        keranjang.clear()
        await query.edit_message_text("Booking dibatalkan.")

    elif data == "konfirmasi":
        if not keranjang:
            await query.answer("Pilih minimal 1 layanan terlebih dahulu!", show_alert=True)
            return

        await query.answer()
        layanan_terpilih = [DAFTAR_LAYANAN[k] for k in DAFTAR_LAYANAN if k in keranjang]
        detail = ", ".join(layanan_terpilih)

        user = update.effective_user
        order_id = database.tambah_pesanan(user.id, user.first_name, detail)
        keranjang.clear()

        await query.edit_message_text(
            f"Booking servis berhasil dicatat!\n"
            f"No. Tiket: #{order_id}\n"
            f"Nama: {user.first_name}\n"
            f"Layanan:\n- " + "\n- ".join(layanan_terpilih) + "\n"
            f"Status: Menunggu Kedatangan\n\n"
            f"Silakan bawa perangkat ke toko dengan menyebutkan No. Tiket di atas."
        )
    elif data.startswith("cancel:"):
            order_id = int(data.split(":", 1)[1])
            berhasil = database.batalkan_pesanan(order_id, update.effective_user.id)
            if berhasil:
                await query.answer("Tiket dibatalkan.")
                await query.edit_message_text(f"Tiket #{order_id} berhasil dibatalkan.")
            else:
                await query.answer(
                    "Tiket tidak bisa dibatalkan (sudah diproses atau sudah dibatalkan).",
                    show_alert=True,
                )

# Riwayat
async def riwayat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    daftar = database.ambil_riwayat_user(user.id)

    if not daftar:
        await update.message.reply_text("Kamu belum punya riwayat booking servis.")
        return

    baris = ["Riwayat Booking Servis Terakhirmu:\n"]
    tombol = []
    for order_id, detail, status, waktu in daftar:
        baris.append(f"Tiket #{order_id} | [{status}]\n   {detail}\n   Waktu: {waktu}")
        if status == "Menunggu Kedatangan":
            tombol.append([
                InlineKeyboardButton(f"Batalkan Tiket #{order_id}", callback_data=f"cancel:{order_id}")
            ])

    markup = InlineKeyboardMarkup(tombol) if tombol else None
    await update.message.reply_text("\n".join(baris), reply_markup=markup)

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
    app.add_handler(CallbackQueryHandler(handle_tombol_pesan))

    print("Bot sedang berjalan... tekan Ctrl+C untuk berhenti.")
    app.run_polling()

if __name__ == "__main__":
    main()
