import os
import logging
import re
from google import genai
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
# ==============================
# SETTINGS
# ==============================
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
BOT_NAME = "ALI NEXUS BOT"
DEVELOPER = "علي عقيل 🫣"
MODEL = "gemini-3.8-flash"
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None
# ==============================
# LANGUAGE MENU
# ==============================
def welcome_menu():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🇸🇦 العربية", callback_data="lang_ar"),
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
        ]
    ])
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
# AI MENU
# ==============================
def ai_menu(lang):
    if lang == "en":
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("🗑 Clear conversation", callback_data="clear_ai")],
            [InlineKeyboardButton("🏠 Home", callback_data="home")],
        ])
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🗑 مسح المحادثة", callback_data="clear_ai")],
        [InlineKeyboardButton("🏠 الرئيسية", callback_data="home")],
    ])
# ==============================
# START
# ==============================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["ai_mode"] = False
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
    if query.data == "lang_ar":
        context.user_data["language"] = "ar"
        context.user_data["ai_mode"] = False
        await query.edit_message_text(
            "🇸🇦 تم اختيار اللغة العربية!\n\nأهلاً بك في ALI NEXUS BOT 🚀",
            reply_markup=main_menu("ar")
        )
        return
    if query.data == "lang_en":
        context.user_data["language"] = "en"
        context.user_data["ai_mode"] = False
        await query.edit_message_text(
            "🇬🇧 English selected!\n\nWelcome to ALI NEXUS BOT 🚀",
            reply_markup=main_menu("en")
        )
        return
    if query.data == "language":
        context.user_data["ai_mode"] = False
        await query.edit_message_text(
            "🌐 اختر لغتك / Choose your language:",
            reply_markup=welcome_menu()
        )
        return
    if query.data == "home":
        context.user_data["ai_mode"] = False
        text = (
            "🚀 Main Menu\n\nChoose a service:"
            if lang == "en"
            else "🚀 القائمة الرئيسية\n\nاختر الخدمة:"
        )
        await query.edit_message_text(
            text,
            reply_markup=main_menu(lang)
        )
        return
    # فتح الذكاء الاصطناعي
    if query.data == "ai":
        context.user_data["ai_mode"] = True
        if lang == "en":
            text = (
                "🤖 Welcome to ALI NEXUS AI!\n\n"
                "Send me your question and I'll try to help you.\n"
                "You can write in Arabic or English."
            )
        else:
            text = (
                "🤖 أهلاً بك في الذكاء الاصطناعي!\n\n"
                "أرسل سؤالك وسأحاول مساعدتك.\n"
                "يمكنك الكتابة بالعربية أو الإنجليزية."
            )
        await query.edit_message_text(
            text,
            reply_markup=ai_menu(lang)
        )
        return
    # مسح المحادثة
    if query.data == "clear_ai":
        context.user_data["ai_history"] = []
        context.user_data["ai_mode"] = True
        text = (
            "🗑 Conversation cleared. Send a new question."
            if lang == "en"
            else "🗑 تم مسح المحادثة. أرسل سؤالك من جديد."
        )
        await query.edit_message_text(
            text,
            reply_markup=ai_menu(lang)
        )
        return
    # بقية الأقسام
    pages = {
        "coding": {
            "ar": "💻 أدوات البرمجة\n\nقريباً ستتوفر أدوات البرمجة.",
            "en": "💻 Coding Tools\n\nComing soon."
        },
        "games": {
            "ar": "🎮 قسم الألعاب\n\nالألعاب قادمة قريباً.",
            "en": "🎮 Games\n\nComing soon."
        },
        "points": {
            "ar": "💎 نظام النقاط\n\nسيتم تفعيله قريباً.",
            "en": "💎 Points System\n\nComing soon."
        },
        "profile": {
            "ar": (
                f"👤 حسابك\n\nالاسم: {query.from_user.first_name}\n"
                f"ID: {query.from_user.id}"
            ),
            "en": (
                f"👤 Your Account\n\nName: {query.from_user.first_name}\n"
                f"ID: {query.from_user.id}"
            )
        },
        "about": {
            "ar": f"🚀 ALI NEXUS BOT\n\nالإصدار: 3.0\nالمطور: {DEVELOPER}",
            "en": f"🚀 ALI NEXUS BOT\n\nVersion: 3.0\nDeveloper: {DEVELOPER}"
        },
        "support": {
            "ar": "📞 الدعم الفني\n\nتواصل مع إدارة البوت للمساعدة.",
            "en": "📞 Support\n\nContact the bot administration for help."
        }
    }
    text = pages.get(query.data, {}).get(
        lang,
        "اختر من القائمة."
    )
    home_text = "🏠 Home" if lang == "en" else "🏠 الرئيسية"
    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton(home_text, callback_data="home")]
        ])
    )
# ==============================
# GEMINI AI
# ==============================
async def ask_gemini(question, history, lang):
    system_instruction = (
        "You are ALI NEXUS BOT, a helpful and friendly AI assistant. "
        "Answer in the same language used by the user, Arabic or English. "
        "Be accurate, clear, and helpful."
    )
    conversation = [
        system_instruction,
        "\nPrevious conversation:\n"
    ]
    for item in history[-10:]:
        conversation.append(
            f"{item['role']}: {item['text']}"
        )
    conversation.append(f"\nUser: {question}\nAssistant:")
    response = await client.aio.models.generate_content(
        model=MODEL,
        contents="\n".join(conversation),
    )
    return response.text or (
        "لم أتمكن من إنشاء إجابة."
        if lang == "ar"
        else "I couldn't generate a response."
    )
# ==============================
# MESSAGE HANDLER
# ==============================
async def handle_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    if not message or not message.text:
        return
    user_text = message.text.strip()
    clean_text = re.sub(r"[؟?!.,،؛:]+", "", user_text.lower())
    creator_questions = [
        "مين صنعك", "من صنعك", "مين عملك", "من عملك",
        "مين مطورك", "من مطورك", "مين برمجك", "من برمجك",
        "مين صاحبك", "من صاحبك", "مين أنشأك", "من أنشأك",
    ]
    english_creator_questions = [
        "who made you", "who created you",
        "who developed you", "who programmed you",
        "who is your developer",
    ]
    if any(q in clean_text for q in creator_questions):
        await message.reply_text("صنعني علي عقيل 🫣")
        return
    if any(q in clean_text for q in english_creator_questions):
        await message.reply_text("I was created by Ali Aqeel 🫣")
        return
    lang = context.user_data.get("language", "ar")
    # إذا كان المستخدم داخل قسم AI
    if context.user_data.get("ai_mode", False):
        if not client:
            await message.reply_text(
                "⚠️ مفتاح Gemini غير موجود في إعدادات البوت."
            )
            return
        history = context.user_data.setdefault("ai_history", [])
        waiting_text = (
            "⏳ Thinking..."
            if lang == "en"
            else "⏳ لحظة، أفكر في إجابتك..."
        )
        waiting = await message.reply_text(waiting_text)
        try:
            answer = await ask_gemini(user_text, history, lang)
            history.append({
                "role": "User",
                "text": user_text
            })
            history.append({
                "role": "Assistant",
                "text": answer
            })
            # الاحتفاظ بآخر 10 رسائل
            context.user_data["ai_history"] = history[-10:]
            await waiting.delete()
            # تقسيم الردود الطويلة
            for i in range(0, len(answer), 4000):
                await message.reply_text(
                    answer[i:i + 4000],
                    reply_markup=ai_menu(lang)
                    if i + 4000 >= len(answer)
                    else None
                )
        except Exception:
            logger.exception("Gemini request failed")
            await waiting.edit_text(
                "⚠️ حدث خطأ أثناء الاتصال بالذكاء الاصطناعي."
                if lang == "ar"
                else "⚠️ An error occurred while contacting AI."
            )
        return
    # الرد خارج قسم AI
    if lang == "en":
        await message.reply_text(
            "🤖 Use the menu buttons to navigate ALI NEXUS BOT.",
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
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is missing!")
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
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
