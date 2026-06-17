import os
import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    BotCommand,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = Groq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = (
    "Ты — Luxify AI, умный и стильный ИИ-ассистент. "
    "Отвечай чётко, полезно и с характером. "
    "Используй эмодзи там где уместно. "
    "Будь дружелюбным, но не навязчивым. "
    "Если не знаешь — честно скажи об этом."
)

# Хранилище истории диалогов
chat_histories: dict = {}

def get_history(user_id: int):
    if user_id not in chat_histories:
        chat_histories[user_id] = []
    return chat_histories[user_id]


# ── Клавиатуры ────────────────────────────────────────────────

def main_menu_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("💬 Начать чат",    callback_data="chat"),
            InlineKeyboardButton("ℹ️ О боте",        callback_data="about"),
        ],
        [
            InlineKeyboardButton("🛠 Возможности",   callback_data="features"),
            InlineKeyboardButton("🔄 Сбросить чат",  callback_data="reset"),
        ],
        [
            InlineKeyboardButton("📞 Поддержка",     callback_data="support"),
        ],
    ])


def back_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("← Главное меню", callback_data="main_menu")]
    ])


# ── Тексты ────────────────────────────────────────────────────

WELCOME_TEXT = """
✨ *Добро пожаловать в Luxify AI*

Привет, {name}! Я твой персональный ИИ-ассистент на базе Llama 3.3 70B.

Я умею:
• Отвечать на любые вопросы
• Помогать с текстами и идеями
• Объяснять сложные темы просто
• Поддерживать диалог с памятью

_Просто напиши мне что-нибудь — и мы начнём_ 👇
"""

ABOUT_TEXT = """
🤖 *Luxify AI — твой умный помощник*

━━━━━━━━━━━━━━━━━━━━
⚙️ *Движок:* Llama 3.3 70B (Groq)
🧠 *Память:* помню весь диалог в сессии
⚡️ *Скорость:* один из самых быстрых ИИ
🌍 *Языки:* русский, английский и другие
━━━━━━━━━━━━━━━━━━━━

Создан для тех, кто ценит качество.
"""

FEATURES_TEXT = """
🛠 *Что умеет Luxify AI*

━━━━━━━━━━━━━━━━━━━━
💡 *Ответы на вопросы*
   Наука, история, технологии — любая тема

✍️ *Работа с текстом*
   Редактура, рерайт, резюме, письма

🧮 *Аналитика*
   Объяснение данных, расчёты, сравнения

💬 *Живой диалог*
   Помню контекст всего разговора

🌐 *Переводы*
   Любые языки мира

🎯 *Идеи и брейншторм*
   Помогу придумать и структурировать
━━━━━━━━━━━━━━━━━━━━

_Просто напиши — я справлюсь_ ✨
"""

SUPPORT_TEXT = """
📞 *Поддержка Luxify AI*

━━━━━━━━━━━━━━━━━━━━
Если что-то пошло не так:

🔄 Попробуй сбросить чат — /reset
🔁 Перезапусти бота — /start
━━━━━━━━━━━━━━━━━━━━

_Luxify AI работает 24/7_ ⚡️
"""

RESET_TEXT = """
🔄 *Чат сброшен*

История диалога очищена.
Начинаем с чистого листа ✨

_Напиши что-нибудь, чтобы начать_
"""


# ── Хэндлеры команд ──────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    name = user.first_name or "друг"
    await update.message.reply_text(
        WELCOME_TEXT.format(name=name),
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )


async def reset_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in chat_histories:
        del chat_histories[user_id]
    await update.message.reply_text(
        RESET_TEXT,
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        FEATURES_TEXT,
        parse_mode="Markdown",
        reply_markup=back_keyboard(),
    )


# ── Хэндлеры кнопок ──────────────────────────────────────────

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "main_menu":
        user = update.effective_user
        name = user.first_name or "друг"
        await query.edit_message_text(
            WELCOME_TEXT.format(name=name),
            parse_mode="Markdown",
            reply_markup=main_menu_keyboard(),
        )
    elif data == "chat":
        await query.edit_message_text(
            "💬 *Режим чата активен*\n\nПросто напиши мне своё сообщение — отвечу сразу ✨",
            parse_mode="Markdown",
            reply_markup=back_keyboard(),
        )
    elif data == "about":
        await query.edit_message_text(
            ABOUT_TEXT,
            parse_mode="Markdown",
            reply_markup=back_keyboard(),
        )
    elif data == "features":
        await query.edit_message_text(
            FEATURES_TEXT,
            parse_mode="Markdown",
            reply_markup=back_keyboard(),
        )
    elif data == "support":
        await query.edit_message_text(
            SUPPORT_TEXT,
            parse_mode="Markdown",
            reply_markup=back_keyboard(),
        )
    elif data == "reset":
        user_id = update.effective_user.id
        if user_id in chat_histories:
            del chat_histories[user_id]
        await query.edit_message_text(
            RESET_TEXT,
            parse_mode="Markdown",
            reply_markup=main_menu_keyboard(),
        )


# ── Хэндлер сообщений ────────────────────────────────────────

async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_text = update.message.text

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action="typing",
    )

    try:
        history = get_history(user_id)
        history.append({"role": "user", "content": user_text})

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + history,
            max_tokens=1024,
        )

        reply = response.choices[0].message.content
        history.append({"role": "assistant", "content": reply})

        # Ограничиваем историю последними 20 сообщениями
        if len(history) > 20:
            chat_histories[user_id] = history[-20:]

        if len(reply) > 4000:
            for i in range(0, len(reply), 4000):
                await update.message.reply_text(reply[i:i+4000])
        else:
            await update.message.reply_text(reply)

    except Exception as e:
        logger.error(f"Groq error: {e}")
        await update.message.reply_text(
            "⚠️ *Что-то пошло не так*\n\nПопробуй ещё раз или напиши /reset",
            parse_mode="Markdown",
        )


# ── Запуск ───────────────────────────────────────────────────

async def post_init(application):
    await application.bot.set_my_commands([
        BotCommand("start",    "🏠 Главное меню"),
        BotCommand("reset",    "🔄 Сбросить историю чата"),
        BotCommand("help",     "🛠 Возможности бота"),
    ])


def main():
    app = (
        ApplicationBuilder()
        .token(TELEGRAM_TOKEN)
        .post_init(post_init)
        .build()
    )

    app.add_handler(CommandHandler("start",  start))
    app.add_handler(CommandHandler("reset",  reset_command))
    app.add_handler(CommandHandler("help",   help_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

    logger.info("✨ Luxify AI запущен")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
