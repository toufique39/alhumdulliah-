import json
import threading
import asyncio
import os
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from listener import start_listener
from utils import log

# ---- Load config.json ----
with open("config.json", "r") as f:
    config = json.load(f)

BOT_TOKEN = config["telegram_token"]
ADMIN_CHAT_ID = config["admin_chat_id"]
ORANGE_SOCKET_URL = config["orange_socket_url"]
PORT = int(os.environ.get("PORT", 10000))

# ---- Flask app for Render keep-alive ----
app = Flask(__name__)

@app.route('/')
def home():
    return "🟢 Orange Carrier Bot is alive and running!"

# ---- Telegram Bot Functions ----
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🤖 Orange Call Bot is online and ready to detect live calls!")

async def notify_admin(app_telegram):
    """Notify admin when bot starts."""
    try:
        await app_telegram.bot.send_message(
            chat_id=ADMIN_CHAT_ID,
            text="🚀 Orange Carrier Bot has started successfully and is now running!"
        )
    except Exception as e:
        log(f"⚠️ Failed to send startup message to admin: {e}")

def run_bot():
    app_telegram = ApplicationBuilder().token(BOT_TOKEN).build()
    app_telegram.add_handler(CommandHandler("start", start))

    # Start listener in background
    threading.Thread(target=start_listener, daemon=True).start()

    # Notify admin after startup
    asyncio.run(notify_admin(app_telegram))

    # Run polling
    app_telegram.run_polling()

# ---- Main entry ----
if __name__ == "__main__":
    log("🚀 Orange Carrier Bot started successfully!")
    threading.Thread(target=run_bot).start()
    app.run(host='0.0.0.0', port=PORT)
