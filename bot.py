
import os
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ChatJoinRequestHandler,
    ContextTypes
)

TOKEN = os.environ["BOT_TOKEN"]
CHANNEL_LINK = os.environ.get(
    "CHANNEL_LINK", "https://t.me/yourchannel"
)

logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👑 Welcome to Auto Request Accept Bot!"
    )

async def join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    req = update.chat_join_request

    try:
        await req.approve()
        await context.bot.send_message(
            chat_id=req.user_chat_id,
            text=(
                "🎉 Welcome to GALI KA RAJA!\n\n"
                "हमारे चैनल से जुड़ने के लिए धन्यवाद ❤️\n\n"
                f"🔗 Channel: {CHANNEL_LINK}"
            )
        )
    except Exception:
        logging.exception("Join request processing failed")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(ChatJoinRequestHandler(join_request))
    app.run_polling()

if __name__ == "__main__":
    main()
