
import os
import logging
import re

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

# ==============================
# BOT SETTINGS
# ==============================

BOT_NAME = "ALI NEXUS BOT"
DEVELOPER = "علي عقيل 🫣"


# ==============================
# MAIN MENU
# ==============================

def main_menu():

    keyboard = [
        [
            InlineKeyboardButton(
                "🤖 الذكاء الاصطناعي",
                callback_data="ai"
            ),
            InlineKeyboardButton(
                "💻 أدوات البرمجة",
                callback_data="coding"
            ),
        ],
        [
            InlineKeyboardButton(
                "🎮 الألعاب",
                callback_data="games"
            ),
            InlineKeyboardButton(
                "💎 النقاط",
                callback_data="points"
            ),
        ],
        [
            InlineKeyboardButton(
                "👤 حسابي",
                callback_data="profile"
            ),
            InlineKeyboardButton(
                "ℹ️ حول البوت",
                callback_data="about"
            ),
        ],
        [
            InlineKeyboardButton(
                "📞 الدعم الفني",
                callback_data="support"
            ),
        ],
    ]

    return InlineKeyboardMarkup(keyboard)


# ==============================
# START COMMAND
# ==============================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "🚀 أهلاً بك في ALI NEXUS BOT\n\n"
        "منصة ذكية متعددة الوظائف.\n"
        "اختر الخدمة التي تريدها:",
        reply_markup=main_menu()
    )


# ==============================
# BUTTON HANDLER
# ==============================

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    if query.data == "home":

        await query.edit_message_text(
            "🚀 القائمة الرئيسية\n\nاختر الخدمة:",
            reply_markup=main_menu()
        )
        return

    pages = {

        "ai":
        "🤖 قسم الذكاء الاصطناعي\n\n"
        "مساعد ALI NEXUS قيد التطوير.",

        "coding":
        "💻 أدوات البرمجة\n\n"
        "قريباً ستتوفر أدوات البرمجة.",

        "games":
        "🎮 قسم الألعاب\n\n"
        "الألعاب قادمة قريباً.",

        "points":
        "💎 نظام النقاط\n\n"
        "سيتم تفعيل نظام النقاط قريباً.",

        "profile":
        f"👤 حسابك\n\n"
        f"الاسم: {query.from_user.first_name}\n"
        f"ID: {query.from_user.id}",

        "about":
        "🚀 ALI NEXUS BOT\n\n"
        "الإصدار: 2.0\n"
        f"المطور: {DEVELOPER}\n\n"
        "منصة متعددة الوظائف.",

        "support":
        "📞 الدعم الفني\n\n"
        "للمساعدة تواصل مع إدارة البوت.",
    }

    text = pages.get(
        query.data,
        "اختر من القائمة الرئيسية."
    )

    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup([
            [
                InlineKeyboardButton(
                    "🏠 الرئيسية",
                    callback_data="home"
                )
            ]
        ])
    )


# ==============================
# DEVELOPER IDENTITY
# ==============================

async def handle_messages(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = update.message

    if not message or not message.text:
        return

    user_text = message.text.strip().lower()

    # Remove punctuation
    clean_text = re.sub(
        r"[؟?!.,،؛:]+",
        "",
        user_text
    )

    creator_questions = [
        "مين صنعك",
        "من صنعك",
        "مين عملك",
        "من عملك",
        "مين مطورك",
        "من مطورك",
        "مين برمجك",
        "من برمجك",
        "مين صاحبك",
        "من صاحبك",
        "مين أنشأك",
        "من أنشأك",
    ]

    if any(question in clean_text for question in creator_questions):

        await message.reply_text(
            "صنعني علي عقيل 🫣"
        )

        return

    await message.reply_text(
        "🤖 أهلاً بك في ALI NEXUS BOT\n\n"
        "اختر الخدمة من القائمة الرئيسية باستخدام /start"
    )


# ==============================
# MAIN
# ==============================

def main():

    if not TOKEN:

        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN is missing!"
        )

    app = (
        ApplicationBuilder()
        .token(TOKEN)
        .build()
    )

    app.add_handler(
        CommandHandler("start", start)
    )

    app.add_handler(
        CallbackQueryHandler(buttons)
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_messages
        )
    )

    print("ALI NEXUS BOT is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
