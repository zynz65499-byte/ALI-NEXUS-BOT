
import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

def main_menu():
    keyboard = [
        [
            InlineKeyboardButton("🤖 الذكاء الاصطناعي", callback_data="ai"),
            InlineKeyboardButton("💻 أدوات البرمجة", callback_data="coding"),
        ],
        [
            InlineKeyboardButton("🎮 الألعاب", callback_data="games"),
            InlineKeyboardButton("💎 النقاط", callback_data="points"),
        ],
        [
            InlineKeyboardButton("👤 حسابي", callback_data="profile"),
            InlineKeyboardButton("ℹ️ حول البوت", callback_data="about"),
        ],
        [
            InlineKeyboardButton("📞 الدعم الفني", callback_data="support"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚀 أهلاً بك في ALI NEXUS BOT\n\n"
        "منصة ذكية متعددة الوظائف.\n"
        "اختر الخدمة التي تريدها:",
        reply_markup=main_menu()
    )


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    pages = {
        "ai": "🤖 قسم الذكاء الاصطناعي\nقريباً...",
        "coding": "💻 قسم البرمجة\nقريباً...",
        "games": "🎮 قسم الألعاب\nقريباً...",
        "points": "💎 قسم النقاط\nقريباً...",
        "profile": f"👤 حسابك\nID: {query.from_user.id}",
        "about": "🚀 ALI NEXUS BOT\nالإصدار: 1.0",
        "support": "📞 الدعم الفني\nتواصل مع إدارة البوت.",
    }

    text = pages.get(query.data, "اختر من القائمة الرئيسية.")

    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🏠 الرئيسية", callback_data="home")]
        ])
    )

    if query.data == "home":
        await query.edit_message_text(
            "🚀 القائمة الرئيسية\nاختر الخدمة:",
            reply_markup=main_menu()
        )


def main():
    if not TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing!")

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))

    print("ALI NEXUS BOT is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
