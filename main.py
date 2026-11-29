
import os
import asyncio
from flask import Flask
from threading import Thread
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

app = Flask(__name__)

@app.route("/")
def home():
    return "Telegram Bot is running!"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك 👋\n"
        "أرسل رسالتك هنا وسيتم استلامها."
    )

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"معرف حسابك هو: {update.effective_user.id}"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if user.id == ADMIN_ID:
        if message.reply_to_message:
            original = message.reply_to_message.text or ""
            for line in original.splitlines():
                if line.startswith("User ID:"):
                    target_id = int(line.split(":", 1)[1].strip())
                    await context.bot.send_message(
                        chat_id=target_id,
                        text=message.text
                    )
                    await message.reply_text("تم إرسال الرد بنجاح ✅")
                    return
        return

    if ADMIN_ID:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=(
                "📩 رسالة جديدة\n\n"
                f"الاسم: {user.full_name}\n"
                f"User ID: {user.id}\n\n"
                f"الرسالة:\n{message.text}"
            )
        )

    await message.reply_text(
        "تم استلام رسالتك بنجاح ✅\n"
        "يرجى الانتظار."
    )

async def main():
    bot = Application.builder().token(TOKEN).build()

    bot.add_handler(CommandHandler("start", start))
    bot.add_handler(CommandHandler("myid", myid))
    bot.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    await bot.initialize()
    await bot.start()
    await bot.updater.start_polling()

    await asyncio.Event().wait()

def run_web():
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )

if __name__ == "__main__":
    Thread(target=run_web, daemon=True).start()
    asyncio.run(main())
