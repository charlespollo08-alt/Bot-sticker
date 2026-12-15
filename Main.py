import asyncio
import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from PIL import Image
import io
from flask import Flask
import threading
import subprocess
import tempfile

TOKEN = os.environ.get("BOT_TOKEN")

app_flask = Flask(__name__)

@app_flask.route('/')
def home():
    return "Bot prendido!"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("¡Hola! 👋 Soy Stickers Peda Bot\n\nMándame una foto y te la convierto en sticker.\nMándame /ayuda para ver los comandos.")

async def ayuda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Mándame cualquier foto y te la hago sticker.\nSi es muy grande la recorto solita a 512x512.")

async def foto_a_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Ya la estoy haciendo sticker... ⏳")
    photo = update.message.photo[-1]
    file = await photo.get_file()
    data = await file.download_as_bytearray()
    img = Image.open(io.BytesIO(data)).convert("RGBA")
    img.thumbnail((512, 512))
    fondo = Image.new("RGBA", (512, 512), (0,0,0,0))
    x = (512 - img.width)//2
    y = (512 - img.height)//2
    fondo.paste(img, (x, y), img)
    salida = io.BytesIO()
    salida.name = "sticker.webp"
    fondo.save(salida, "WEBP")
    salida.seek(0)
    await update.message.reply_sticker(sticker=salida)
    await update.message.reply_text("Listo! ✅ Mándame otra si quieres."), 
    
async def video_a_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Ya la estoy haciendo video-sticker... 🎬")
    video = update.message.video
    file = await video.get_file()
    data = await file.download_as_bytearray()
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as f_in:
        f_in.write(data)
        in_path = f_in.name
    out_path = in_path.replace(".mp4", ".webm")
    subprocess.run(["ffmpeg", "-y", "-i", in_path, "-t", "3", "-vf", "scale=512:512:force_original_aspect_ratio=decrease,pad=512:512:(ow-iw)/2:(oh-ih)/2,format=yuva420p", "-c:v", "libvpx-vp9", "-b:v", "256k", "-an", out_path], check=True)
    with open(out_path, "rb") as f:
        await update.message.reply_sticker(sticker=f)
    await update.message.reply_text("¡Listo! ✅ Mándame otro si quieres.")
def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app_flask.run(host="0.0.0.0", port=port)

def main():
    threading.Thread(target=run_flask, daemon=True).start()
    asyncio.set_event_loop(asyncio.new_event_loop())
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ayuda", ayuda))
    app.add_handler(MessageHandler(filters.PHOTO, foto_a_sticker))
    app.add_handler(MessageHandler(filters.VIDEO, video_a_sticker))
    app.run_polling()

if __name__ == "__main__":
    main()
