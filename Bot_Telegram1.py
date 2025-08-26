from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import os
import random
import asyncio
import requests
import google.generativeai as genai

TOKEN = "8438182235:AAFcGxS6G9AwmIqzLxzpx8OEi9QMCC7-MGk"
GEMINI_API_KEY = "AIzaSyCmU84ZasmsOfE2It6QiMPPQjMDSXL_CDw"
API_URL = "https://www.tikwm.com/api/"

absen_list = []
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f'/foto = Memberikan gambar Elaina(My Wife)'
                                    '/tiktok_download (link video tiktok) = untuk mendownload video tiktok tanpa watermark'
                                    '/gemini <pertanyaan kamu = untuk mengakses gemini ai')
    
async def absen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user.first_name
    if user not in absen_list:
        absen_list.append(user)
        await update.message.reply_text(f"{user} Sudah absen!")
        
    else:
        await update.message.reply_text(f"{user}, kamu sudah absen sebelumnya")
        
async def rekap(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not absen_list:
        await update.message.reply_text("Belum ada yang absen!")
        
    else:
        data = "\n".join(absen_list)
        await update.message.reply_text(f"Daftar Absen:\n{data}")
        
async def foto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(f"Kirim format: /foto <nama karakter>")
        return
    
    karakter = "_".join(context.args).lower()
    url = f"https://danbooru.donmai.us/posts.json?tags={karakter}+rating:safe&limit=50"

    
    try:
        res = requests.get(url).json()
        if not res:
            await update.message.reply_text(f"Gambar tidak ditemukan")
            return
        
        post = random.choice(res)
        image_url = post.get("file_url") or post.get("large_file_url") or post.get("preview_file_url")
        
        if image_url:
            await update.message.reply_photo(image_url)
        else:
            await update.message.reply_text(f"Gambar tidak bisa diambil")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")
    
async def reminder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text(f"Format: /ingatkan <menit> <pesan>")
        return
    try:
        menit = int(context.args[0])
    except ValueError:
        await update.message.reply_text("Menit harus angka!")
        return
    pesan = "".join(context.args[1:])
    await update.message.reply_text(f"Baik saya akan mengingatkan dalam {menit} menit.")
    await asyncio.sleep(menit*60)
    await update.message.reply_text(f"Pengingat: {pesan}")
    
async def tiktok_download(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    
    if "tiktok.com" not in url:
        await update.message.reply_text("Kirim link video TikTok yang valid!")
        return
    
    try:
        res = requests.get(API_URL, params={"url": url}).json()
        
        if res.get("data"):
            data = res["data"]
            # Coba ambil url video yang tersedia
            video_url = data.get("hdplay") or data.get("play") or data.get("wmplay")
            title = data.get("title", "Video TikTok")
            
            if video_url:
                await update.message.reply_text(f"{title}")
                await update.message.reply_video(video_url, caption="Download tanpa watermark selesai!")
            else:
                await update.message.reply_text("Tidak ditemukan link video. Coba lagi!")
                
        else:
            await update.message.reply_text("Gagal ambil video. API tidak mengembalikan data.")
    except Exception as e:
        await update.message.reply_text(f"Error: {str(e)}")
        
async def gemini(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(f"Gunakan: /gemini <pertanyaan kamu>")
        return
    
    promp = "".join(context.args)
    
    try:
        response = model.generate_content(promp)
        await update.message.reply_text(response.text[:4000])
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")
              
app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("absen", absen))
app.add_handler(CommandHandler("rekap", rekap))
app.add_handler(CommandHandler("foto", foto))
app.add_handler(CommandHandler("reminder", reminder))
app.add_handler(CommandHandler("tiktok_download", tiktok_download))
app.add_handler(CommandHandler("gemini", gemini))

print("Bot Berjalan...")
app.run_polling()