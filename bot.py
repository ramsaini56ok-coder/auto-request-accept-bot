
import os
import logging
import sqlite3

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    ChatJoinRequestHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ["ADMIN_ID"])
CHANNEL_LINK = os.environ["CHANNEL_LINK"]
PORT = int(os.environ.get("PORT", "10000"))
RENDER_URL = os.environ["RENDER_EXTERNAL_URL"]

DB = "users.db"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY
            )
        """)


def save_user(user_id):
    with sqlite3.connect(DB) as con:
        con.execute(
            "INSERT OR IGNORE INTO users VALUES (?)",
            (user_id,)
        )


def get_users():
    with sqlite3.connect(DB) as con:
        return [
            row[0] for row in
            con.execute("SELECT user_id FROM users").fetchall()
        ]



async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    save_user(user.id)

    await update.message.reply_text(
        "👑 क्या आप भी एक महीने में ₹8,000 तक कमाना चाहते हैं?\n\n"
        "🔥 इस बॉट को अपने Telegram चैनल पर Admin बनाइए।\n\n"
        "🤖 यह बॉट आपके चैनल की Join Requests ऑटोमैटिक Accept करेगा।\n\n"
        "💰 अपने चैनल से कमाई करने का मौका पाएँ।\n\n"
        "📢 कमाई और पैसे निकालने की शर्तें लागू होंगी।"
    )




async def join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    req = update.chat_join_request

    try:
        await req.approve()

        keyboard = [
            [
                InlineKeyboardButton(
                    "🚀 START BOT",
                    url="https://t.me/AutooRequestEarnBot?start=joined"
                )
            ]
        ]

        await context.bot.send_message(
            chat_id=req.user_chat_id,
            text=(
                "🎉 Welcome to BOSS 👑\n\n"
                "🎁 Free Membership के लिए हमारे दूसरे चैनल को Join करो।\n\n"
                "🔥 यहाँ मैंने एक जोड़ी भी डाली है।\n\n"
                "👇 Join करने के लिए नीचे लिंक है\n\n"
                "https://t.me/+--McyEF5ohA2MmI1"
            ),
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    except Exception:
        logger.exception("Join request processing failed")



async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    keyboard = [
        [InlineKeyboardButton("👥 Total Users", callback_data="stats")],
        [InlineKeyboardButton("📢 Broadcast", callback_data="broadcast")],
    ]

    await update.message.reply_text(
        "👑 GALI KA RAJA ADMIN PANEL",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.from_user.id != ADMIN_ID:
        return

    if query.data == "stats":
        await query.message.reply_text(
            f"👥 Total registered users: {len(get_users())}"
        )

    elif query.data == "broadcast":
        context.user_data["broadcast_mode"] = True
        await query.message.reply_text(
            "📢 अपना मैसेज भेजो।\n"
            "यह सभी registered users को भेजा जाएगा।\n"
            "रद्द करने के लिए /cancel दबाओ।"
        )


async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    if not context.user_data.get("broadcast_mode"):
        return

    context.user_data["broadcast_mode"] = False
    message = update.message.text

    success = 0
    failed = 0

    for user_id in get_users():
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=message
            )
            success += 1
        except Exception:
            failed += 1

    await update.message.reply_text(
        f"✅ Sent: {success}\n❌ Failed: {failed}"
    )


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["broadcast_mode"] = False
    await update.message.reply_text("Broadcast cancelled.")


def main():
    init_db()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CommandHandler("cancel", cancel))
    app.add_handler(ChatJoinRequestHandler(join_request))
    app.add_handler(CallbackQueryHandler(panel))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, broadcast)
    )

    print("GALI KA RAJA BOT STARTED!")

    app.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path=TOKEN,
        webhook_url=f"{RENDER_URL}/{TOKEN}",
        allowed_updates=Update.ALL_TYPES
    )


if __name__ == "__main__":
    main()
