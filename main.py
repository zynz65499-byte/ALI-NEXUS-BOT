
import os
import logging
from google import genai
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# =====================================
# SETTINGS
# =====================================

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

BOT_NAME = "ALI NEXUS BOT"
DEVELOPER = "علي عقيل 🫣"
MODEL = "gemini-3.5-flash-lite"

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None


# =====================================
# TRANSLATIONS
# =====================================

TEXTS = {
    "ar": {
        "welcome": "أهلاً بك في ALI NEXUS BOT 🤖\n\nاختر لغتك:",
        "menu": "🚀 أهلاً بك في ALI NEXUS BOT\n\nاختر من القائمة:",
        "ai": "🤖 الذكاء الاصطناعي",
        "coding": "💻 البرمجة",
        "games": "🎮 الألعاب",
        "points": "⭐ النقاط",
        "profile": "👤 حسابي",
        "about": "ℹ️ حول البوت",
        "support": "📞 الدعم",
        "language": "🌐 تغيير اللغة",
        "home": "🏠 الرئيسية",
        "clear": "🗑️ مسح المحادثة",
        "ai_msg": "🤖 أرسل سؤالك الآن وسأحاول مساعدتك.",
        "cleared": "✅ تم مسح المحادثة.",
        "about_msg": f"🤖 {BOT_NAME}\n👨‍💻 المطور: {DEVELOPER}",
        "points_msg": "⭐ نظام النقاط قيد التطوير.",
        "profile_msg": "👤 ملفك الشخصي\n\n🆔 رقم حسابك: ",
        "coding_msg": "💻 أرسل طلبك البرمجي وسأساعدك.",
        "games_msg": "🎮 قسم الألعاب قيد التطوير.",
        "support_msg": "📞 للتواصل مع الدعم، تواصل مع المطور.",
        "error": "⚠️ حدث خطأ أثناء الاتصال بالذكاء الاصطناعي. حاول مرة أخرى.",
        "thinking": "⏳ جاري التفكير...",
    },
    "en": {
        "welcome": "Welcome to ALI NEXUS BOT 🤖\n\nChoose your language:",
        "menu": "🚀 Welcome to ALI NEXUS BOT\n\nChoose an option:",
        "ai": "🤖 Artificial Intelligence",
        "coding": "💻 Programming",
        "games": "🎮 Games",
        "points": "⭐ Points",
        "profile": "👤 My Profile",
        "about": "ℹ️ About",
        "support": "📞 Support",
        "language": "🌐 Change Language",
        "home": "🏠 Home",
        "clear": "🗑️ Clear Chat",
        "ai_msg": "🤖 Send your question and I will try to help.",
        "cleared": "✅ Conversation cleared.",
        "about_msg": f"🤖 {BOT_NAME}\n👨‍💻 Developer: {DEVELOPER}",
        "points_msg": "⭐ Points system is under development.",
        "profile_msg": "👤 Your profile\n\n🆔 Your ID: ",
        "coding_msg": "💻 Send your programming request and I will help.",
        "games_msg": "🎮 Games section is under development.",
        "support_msg": "📞 Contact the developer for support.",
        "error": "⚠️ AI connection error. Please try again.",
        "thinking": "⏳ Thinking...",
    },
}


def get_lang(context):
    return context.user_data.get("language", "ar")


def main_keyboard(lang):
    t = TEXTS[lang]
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(t["ai"], callback_data="ai"),
            InlineKeyboardButton(t["coding"], callback_data="coding"),
        ],
        [
            InlineKeyboardButton(t["games"], callback_data="games"),
            InlineKeyboardButton(t["points"], callback_data="points"),
        ],
        [
            InlineKeyboardButton(t["profile"], callback_data="profile"),
            InlineKeyboardButton(t["about"], callback_data="about"),
        ],
        [
            InlineKeyboardButton(t["support"], callback_data="support"),
            InlineKeyboardButton(t["language"], callback_data="language"),
        ],
    ])


def ai_keyboard(lang):
    t = TEXTS[lang]
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t["clear"], callback_data="clear")],
        [InlineKeyboardButton(t["home"], callback_data="home")],
    ])


def language_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🇸🇦 العربية", callback_data="lang_ar"),
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
        ]
    ])


# =====================================
# START COMMAND
# =====================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["ai_history"] = []

    await update.message.reply_text(
        "أهلاً بك في ALI NEXUS BOT 🤖\n\nاختر لغتك / Choose your language:",
        reply_markup=language_keyboard(),
    )


# =====================================
# CALLBACK BUTTONS
# =====================================

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "lang_ar":
        context.user_data["language"] = "ar"
        lang = "ar"

    elif data == "lang_en":
        context.user_data["language"] = "en"
        lang = "en"

    else:
        lang = get_lang(context)

    t = TEXTS[lang]

    if data in ("lang_ar", "lang_en", "home"):
        await query.edit_message_text(
            t["menu"],
            reply_markup=main_keyboard(lang),
        )
        return

    if data == "language":
        await query.edit_message_text(
            "اختر اللغة / Choose language:",
            reply_markup=language_keyboard(),
        )
        return

    if data == "ai":
        context.user_data["mode"] = "ai"
        await query.edit_message_text(
            t["ai_msg"],
            reply_markup=ai_keyboard(lang),
        )
        return

    if data == "clear":
        context.user_data["ai_history"] = []
        await query.edit_message_text(
            t["cleared"],
            reply_markup=ai_keyboard(lang),
        )
        return

    if data == "coding":
        context.user_data["mode"] = "ai"
        await query.edit_message_text(
            t["coding_msg"],
            reply_markup=ai_keyboard(lang),
        )
        return

    pages = {
        "games": "games_msg",
        "points": "points_msg",
        "profile": "profile_msg",
        "about": "about_msg",
        "support": "support_msg",
    }

    if data in pages:
        message = t[pages[data]]

        if data == "profile":
            message += str(query.from_user.id)

        await query.edit_message_text(
            message,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton(t["home"], callback_data="home")]
            ]),
        )


# =====================================
# GEMINI AI
# =====================================

async def ask_gemini(question, history):
    conversation = ""

    for item in history[-10:]:
        conversation += (
            f"User: {item['user']}\n"
            f"Assistant: {item['assistant']}\n"
        )

    prompt = f"""
You are ALI NEXUS BOT, an intelligent Arabic and English assistant.

Developer: {DEVELOPER}

Rules:
- Answer in the same language as the user.
- Help with programming, Python, websites, Telegram bots, and general questions.
- Explain clearly and accurately.
- Provide complete code when the user asks for complete code.
- If asked who created you, answer: {DEVELOPER}
- Do not invent facts.

Previous conversation:
{conversation}

User question:
{question}
"""

    response = await client.aio.models.generate_content(
        model=MODEL,
        contents=prompt,
    )

    return response.text or "لم أتمكن من إنشاء إجابة. حاول مرة أخرى."


# =====================================
# MESSAGE HANDLER
# =====================================

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    lang = get_lang(context)
    t = TEXTS[lang]

    mode = context.user_data.get("mode")

    if mode != "ai":
        await update.message.reply_text(
            t["menu"],
            reply_markup=main_keyboard(lang),
        )
        return

    question = update.message.text

    status = await update.message.reply_text(t["thinking"])

    try:
        history = context.user_data.get("ai_history", [])

        answer = await ask_gemini(question, history)

        history.append({
            "user": question,
            "assistant": answer,
        })

        context.user_data["ai_history"] = history[-10:]

        await status.delete()

        # Telegram message limit
        for i in range(0, len(answer), 4000):
            await update.message.reply_text(
                answer[i:i + 4000],
                reply_markup=ai_keyboard(lang) if i + 4000 >= len(answer) else None,
            )

    except Exception:
        logging.exception("Gemini request failed")

        await status.edit_text(
            t["error"],
            reply_markup=ai_keyboard(lang),
        )


# =====================================
# MAIN
# =====================================

def main():
    if not TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing!")

    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is missing!")

    application = ApplicationBuilder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(buttons))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    print(f"{BOT_NAME} is running...")

    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
