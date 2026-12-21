
import os
import logging
import sqlite3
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

DB_FILE = "ali_nexus_memory.db"

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None


# =====================================
# DATABASE
# =====================================

def db_connect():
    return sqlite3.connect(DB_FILE)


def init_db():
    with db_connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                language TEXT DEFAULT 'ar'
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                user_message TEXT NOT NULL,
                ai_message TEXT NOT NULL
            )
        """)


def save_language(user_id, language):
    with db_connect() as db:
        db.execute(
            """
            INSERT INTO users (user_id, language)
            VALUES (?, ?)
            ON CONFLICT(user_id)
            DO UPDATE SET language = excluded.language
            """,
            (user_id, language),
        )


def load_language(user_id):
    with db_connect() as db:
        result = db.execute(
            "SELECT language FROM users WHERE user_id = ?",
            (user_id,),
        ).fetchone()

    return result[0] if result else "ar"


def save_conversation(user_id, question, answer):
    with db_connect() as db:
        db.execute(
            """
            INSERT INTO conversations
            (user_id, user_message, ai_message)
            VALUES (?, ?, ?)
            """,
            (user_id, question, answer),
        )

        # Keep the latest 30 conversation pairs per user.
        db.execute(
            """
            DELETE FROM conversations
            WHERE user_id = ?
            AND id NOT IN (
                SELECT id FROM conversations
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT 30
            )
            """,
            (user_id, user_id),
        )


def load_history(user_id):
    with db_connect() as db:
        rows = db.execute(
            """
            SELECT user_message, ai_message
            FROM conversations
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 10
            """,
            (user_id,),
        ).fetchall()

    rows.reverse()

    return [
        {"user": row[0], "assistant": row[1]}
        for row in rows
    ]


def clear_history(user_id):
    with db_connect() as db:
        db.execute(
            "DELETE FROM conversations WHERE user_id = ?",
            (user_id,),
        )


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
        "ai_msg": "🤖 أرسل سؤالك الآن وسأتذكر سياق محادثتنا.",
        "cleared": "✅ تم مسح ذاكرتك المحادثية.",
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
        "ai_msg": "🤖 Send your question. I will remember our conversation.",
        "cleared": "✅ Your conversation memory has been cleared.",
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


def get_lang(user_id):
    return load_language(user_id)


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
# START
# =====================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    lang = load_language(user_id)

    await update.message.reply_text(
        TEXTS[lang]["welcome"],
        reply_markup=language_keyboard(),
    )


# =====================================
# BUTTONS
# =====================================

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = query.data

    if data == "lang_ar":
        save_language(user_id, "ar")
        lang = "ar"

    elif data == "lang_en":
        save_language(user_id, "en")
        lang = "en"

    else:
        lang = load_language(user_id)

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
        clear_history(user_id)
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
            message += str(user_id)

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

    for item in history:
        conversation += (
            f"User: {item['user']}\n"
            f"Assistant: {item['assistant']}\n"
        )

    prompt = f"""
You are {BOT_NAME}, an intelligent Arabic and English assistant.

Developer: {DEVELOPER}

Your memory rules:
- Use the previous conversation to remember useful information.
- If the user previously told you their name, remember it.
- Do not invent a name or personal information.
- If you do not know something, say so honestly.
- Answer in the same language as the user's latest message.

Your capabilities:
- Programming and Python.
- Websites and web development.
- Telegram bots.
- General questions and explanations.

Previous conversation:
{conversation}

Current user message:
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

    user_id = update.effective_user.id
    lang = load_language(user_id)
    t = TEXTS[lang]

    if context.user_data.get("mode") != "ai":
        await update.message.reply_text(
            t["menu"],
            reply_markup=main_keyboard(lang),
        )
        return

    question = update.message.text
    status = await update.message.reply_text(t["thinking"])

    try:
        history = load_history(user_id)
        answer = await ask_gemini(question, history)

        save_conversation(user_id, question, answer)

        await status.delete()

        for i in range(0, len(answer), 4000):
            chunk = answer[i:i + 4000]

            await update.message.reply_text(
                chunk,
                reply_markup=(
                    ai_keyboard(lang)
                    if i + 4000 >= len(answer)
                    else None
                ),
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

    init_db()

    application = ApplicationBuilder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(buttons))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    print(f"{BOT_NAME} is running with permanent memory...")

    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
