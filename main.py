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

BOT_NAME = "ALI NEXUS BOT"
DEVELOPER = "علي عقيل 🫣"


# ==============================
# LANGUAGE MENU
# ==============================

def welcome_menu():
    keyboard = [
        [
            InlineKeyboardButton(
                "🇸🇦 العربية",
                callback_data="lang_ar"
            ),
            InlineKeyboardButton(
                "🇬🇧 English",
                callback_data="lang_en"
            ),
        ]
    ]

    return InlineKeyboardMarkup(keyboard)


# ==============================
# MAIN MENU
# ==============================

def main_menu(lang="ar"):

    if lang == "en":
        keyboard = [
            [InlineKeyboardButton("🤖 AI Assistant", callback_data="ai")],
            [InlineKeyboardButton("💻 Coding Tools", callback_data="coding")],
            [InlineKeyboardButton("🎮 Games", callback_data="games")],
            [InlineKeyboardButton("💎 Points", callback_data="points")],
            [
                InlineKeyboardButton("👤 My Account", callback_data="profile"),
                InlineKeyboardButton("ℹ️ About", callback_data="about"),
            ],
            [InlineKeyboardButton("📞 Support", callback_data="support")],
            [InlineKeyboardButton("🌐 Change Language", callback_data="language")],
        ]

    else:
        keyboard = [
            [InlineKeyboardButton("🤖 الذكاء الاصطناعي", callback_data="ai")],
            [InlineKeyboardButton("💻 أدوات البرمجة", callback_data="coding")],
            [InlineKeyboardButton("🎮 الألعاب", callback_data="games")],
            [InlineKeyboardButton("💎 النقاط", callback_data="points")],
            [
                InlineKeyboardButton("👤 حسابي", callback_data="profile"),
                InlineKeyboardButton("ℹ️ حول البوت", callback_data="about"),
            ],
            [InlineKeyboardButton("📞 الدعم الفني", callback_data="support")],
            [InlineKeyboardButton("🌐 تغيير اللغة", callback_data="language")],
        ]

    return InlineKeyboardMarkup(keyboard)


# ==============================
# START
# ==============================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "🚀 أهلاً بك في ALI NEXUS BOT\n\n"
        "Welcome to ALI NEXUS BOT\n\n"
        "🌐 اختر لغتك / Choose your language:",
        reply_markup=welcome_menu()
    )


# ==============================
# BUTTON HANDLER
# ==============================

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    await query.answer()

    lang = context.user_data.get("language", "ar")

    # اختيار العربية
    if query.data == "lang_ar":
        context.user_data["language"] = "ar"

        await query.edit_message_text(
            "🇸🇦 تم اختيار اللغة العربية بنجاح!\n\n"
            "أهلاً بك في ALI NEXUS BOT 🚀",
            reply_markup=main_menu("ar")
        )
        return

    # اختيار الإنجليزية
    if query.data == "lang_en":
        context.user_data["language"] = "en"

        await query.edit_message_text(
            "🇬🇧 English selected successfully!\n\n"
            "Welcome to ALI NEXUS BOT 🚀",
            reply_markup=main_menu("en")
        )
        return

    # تغيير اللغة
    if query.data == "language":
        await query.edit_message_text(
            "🌐 اختر لغتك / Choose your language:",
            reply_markup=welcome_menu()
        )
        return

    # الرئيسية
    if query.data == "home":
        if lang == "en":
            text = "🚀 Main Menu\n\nChoose a service:"
        else:
            text = "🚀 القائمة الرئيسية\n\nاختر الخدمة:"

        await query.edit_message_text(
            text,
            reply_markup=main_menu(lang)
        )
        return

    # الصفحات العربية والإنجليزية
    pages = {
        "ai": {
            "ar": "🤖 قسم الذكاء الاصطناعي\n\nالمساعد الذكي قيد التطوير.",
            "en": "🤖 AI Assistant\n\nThe AI assistant is under development."
        },

        "coding": {
            "ar": "💻 أدوات البرمجة\n\nقريباً ستتوفر أدوات البرمجة.",
            "en": "💻 Coding Tools\n\nCoding tools are coming soon."
        },

        "games": {
            "ar": "🎮 قسم الألعاب\n\nالألعاب قادمة قريباً.",
            "en": "🎮 Games\n\nGames are coming soon."
        },

        "points": {
            "ar": "💎 نظام النقاط\n\nسيتم تفعيل نظام النقاط قريباً.",
            "en": "💎 Points System\n\nThe points system is coming soon."
        },

        "profile": {
            "ar": (
                "👤 حسابك\n\n"
                f"الاسم: {query.from_user.first_name}\n"
                f"ID: {query.from_user.id}"
            ),
            "en": (
                "👤 Your Account\n\n"
                f"Name: {query.from_user.first_name}\n"
                f"ID: {query.from_user.id}"
            )
        },

        "about": {
            "ar": (
                "🚀 ALI NEXUS BOT\n\n"
                "الإصدار: 2.0\n"
                f"المطور: {DEVELOPER}\n\n"
                "منصة متعددة الوظائف."
            ),
            "en": (
                "🚀 ALI NEXUS BOT\n\n"
                "Version: 2.0\n"
                f"Developer: {DEVELOPER}\n\n"
                "A multi-purpose platform."
            )
        },

        "support": {
            "ar": "📞 الدعم الفني\n\nللمساعدة تواصل مع إدارة البوت.",
            "en": "📞 Support\n\nContact the bot administration for help."
        }
    }

    text = pages.get(query.data, {}).get(
        lang,
        "اختر من القائمة الرئيسية."
    )

    home_text = "🏠 الرئيسية" if lang == "ar" else "🏠 Home"

    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup([
            [
                InlineKeyboardButton(
                    home_text,
                    callback_data="home"
                )
            ]
        ])
    )


# ==============================
# MESSAGE HANDLER
# ==============================

async def handle_messages(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = update.message

    if not message or not message.text:
        return

    user_text = message.text.strip().lower()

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

    english_creator_questions = [
        "who made you",
        "who created you",
        "who developed you",
        "who programmed you",
        "who is your developer",
    ]

    if any(q in clean_text for q in creator_questions):
        await message.reply_text("صنعني علي عقيل 🫣")
        return

    if any(q in clean_text for q in english_creator_questions):
        await message.reply_text("I was created by Ali Aqeel 🫣")
        return

    lang = context.user_data.get("language", "ar")

    if lang == "en":
        await message.reply_text(
            "🤖 Please use the buttons to navigate ALI NEXUS BOT.",
            reply_markup=main_menu("en")
        )
    else:
        await message.reply_text(
            "🤖 استخدم أزرار القائمة للتنقل في ALI NEXUS BOT.",
            reply_markup=main_menu("ar")
        )


# ==============================
# MAIN
# ==============================

def main():

    if not TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing!")

    app = (
        ApplicationBuilder()
        .token(TOKEN)
        .build()
    )

    app.add_handler(CommandHandler("start", start))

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
