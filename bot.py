from telegram import Update
from telegram.ext import MessageHandler, filters
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from dotenv import load_dotenv
import os
import whisper
import requests
import re
import yt_dlp
import asyncio



load_dotenv()

model = whisper.load_model("base")

def download_audio(url):
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'outtmpl': 'audio',
        'cookiefile': 'cookies.txt',      # ← Use this
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

async def voice_handler(update, context):
    file_id = update.message.voice.file_id  # this is the voice tag or the coat check ticket
    file = await context.bot.get_file(file_id) #this gets the audio files id like a coat check counter giving a token to collect the coat later
    
    await file.download_to_drive("voice.ogg") # this uses the file id to locally downold the audio to system
    
    result = model.transcribe("voice.ogg")

    words = result["text"].split()

    if "play" in words:
        play_index  = words.index('play')
        song_name = "+".join(words[play_index + 1:])
        await update.message.reply_text("🔍 scanning the grid...")
        await asyncio.sleep(2)
        response = requests.get(f'https://www.youtube.com/results?search_query={song_name}')
        await update.message.reply_text("🎯 target acquired...")
        await asyncio.sleep(2)
        match = re.search(r'watch\?v=([a-zA-Z0-9_-]+)', response.text)
        await update.message.reply_text("⚡ extracting audio signature...")
        await asyncio.sleep(2)
        download_audio(f'https://www.youtube.com/watch?v={match.group(1)}')
        await update.message.reply_text("📡 downloading to local core...")
        await asyncio.sleep(2)
        await update.message.reply_audio(open('audio.mp3', 'rb'))
        await update.message.reply_text("🎵 enjoy boss.")
    else:
        await update.message.reply_text("I couldn’t catch that beat 🎵 Try a different prompt")
        
async def play(update, context):
    await update.message.reply_text("you've just pressed play.....")

    


app = ApplicationBuilder().token(os.getenv("BOT_TOKEN")).build()

app.add_handler(MessageHandler(filters.VOICE & ~filters.COMMAND, voice_handler))
app.add_handler(CommandHandler("play", play))

app.run_polling()






