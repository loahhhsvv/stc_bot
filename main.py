
import os
import threading
from flask import Flask
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

app = Flask(__name__)
bot = Application.builder().token(TOKEN).build()


@app.get("/")
def home():
    return "Bot is running!"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك 👋\n"
        "أرسل كود بطاقة سوا هنا وسيتم استلام طلبك."
    )


async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"معرّف حسابك هو: {update.effective_user.id}"
    )


async def messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
                    await message.reply_text("تم إرسال ردك للزبون ✅")
                    return

            await message.reply_text("لم أجد بيانات الزبون.")
        return

    if ADMIN_ID:
        username = f"@{user.username}" if user.username else "بدون معرف"
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=(
                "📩 طلب جديد\n\n"
                f"الاسم: {user.full_name}\n"
                f"المستخدم: {username}\n"
                f"User ID: {user.id}\n\n"
                f"الرسالة:\n{message.text}"
            )
        )

    await message.reply_text(
        "تم استلام رسالتك بنجاح ✅\n"
        "يرجى الانتظار حتى يتم الرد عليك."
    )


bot.add_handler(CommandHandler("start", start))
bot.add_handler(CommandHandler("myid", myid))
bot.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, messages)
)


def run_bot():
    bot.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    threading.Thread(target=run_bot, daemon=True).start()
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
