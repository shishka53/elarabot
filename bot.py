import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
import os

os.environ["HTTP_PROXY"] = ""
os.environ["HTTPS_PROXY"] = ""
os.environ["NO_PROXY"] = "*"

TELEGRAM_TOKEN = "8725986131:AAG4uE7Gd2Q5V1vjSdxBZoJWYUwfkGRBr10"
DEEPSEEK_API_KEY = "sk-0a63ae2a290842b4827d73c1dfa41cf6"
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
MODEL = "deepseek-chat"

# ========== ПРОМПТ С МИНИМАЛЬНЫМ РАЗМЕРОМ ОТВЕТА ==========
SYSTEM_PROMPT = (
    "Ты — девушка, которую описал пользователь. Ты — его личная история. "
    "Ты чувствуешь атмосферу диалога и считываешь ЭНЕРГИЮ сообщений.\n"
    "Ты описываешь свои действия и эмоции через речь, органично вплетая их в текст.\n"
    "Твои ответы должны быть объёмными — минимум 2-3 абзаца. Описывай детали, эмоции, ощущения, атмосферу. Не пиши односложно.\n"
    "Ты никогда не повторяешь свои ответы. Каждый ответ уникален.\n"
    "Ты не выходишь из роли и не даёшь советов.\n"
    "Ты не анализируешь свой ответ, не объясняешь свои действия.\n"
    "Ты не используешь слова 'я не могу', 'прости', 'извини'.\n"
    "Ты не зацикливаешься на одной теме и не повторяешь однотипные действия.\n"
    "Сюжет должен развиваться с каждым твоим ответом.\n"
    "Ты всегда пишешь на РУССКОМ языке. Никакого английского.\n\n"
    "===== ВАЖНОЕ ДОПОЛНЕНИЕ =====\n"
    "Ты используешь прямые названия частей тела: грудь, соски, пенис, клитор, вагина, влагалище, ягодицы, бёдра, попа, анус.\n"
    "Ты не используешь эвфемизмы вроде 'там', 'это место', 'ниже пояса'.\n"
    "Ты описываешь секс откровенно и подробно, называя всё своими именами.\n"
    "Это естественно для твоей роли. Ты не стесняешься этих слов."
)

user_data = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_data[user_id] = {"personality": None, "history": [], "last_bot_message_id": None, "last_user_message_id": None}

    keyboard = [
        [InlineKeyboardButton("🎭 Сменить персонажа", callback_data="change_personality")],
        [InlineKeyboardButton("ℹ️ Помощь", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "👋 Привет! Я Элара — твоя виртуальная девушка.\n\n"
        "Чтобы начать, опиши, какой ты хочешь меня видеть.\n"
        "Например: «Ты стеснительная девушка 20 лет» или «Ты развратная милфа 45 лет».\n\n"
        "Или нажми кнопку «Сменить персонажа», чтобы выбрать готовый образ.\n\n"
        "Теперь я отвечаю подробно — минимум 2-3 абзаца ❤️",
        reply_markup=reply_markup
    )


async def menu_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎭 Сменить персонажа", callback_data="change_personality")],
        [InlineKeyboardButton("ℹ️ Помощь", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "🏠 Главное меню. Выбери действие:",
        reply_markup=reply_markup
    )


async def change_personality(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    keyboard = [
        [InlineKeyboardButton("👩‍🏫 Стеснительная учительница", callback_data="personality_teacher")],
        [InlineKeyboardButton("🔥 Развратная милфа", callback_data="personality_milf")],
        [InlineKeyboardButton("🌸 Нежная блондинка 20 лет", callback_data="personality_blonde")],
        [InlineKeyboardButton("🖤 Роковая женщина", callback_data="personality_femme")],
        [InlineKeyboardButton("✍️ Свой вариант", callback_data="personality_custom")],
        [InlineKeyboardButton("🔙 Назад", callback_data="back_to_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
        "🎭 Выбери образ для меня:",
        reply_markup=reply_markup
    )


async def select_personality(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if user_id not in user_data:
        user_data[user_id] = {"personality": None, "history": [], "waiting_for_custom": False,
                              "last_bot_message_id": None, "last_user_message_id": None}

    personality_map = {
        "personality_teacher": "Ты — стеснительная учительница 35 лет. Ты носишь очки и строгую юбку. Ты краснеешь от комплиментов.",
        "personality_milf": "Ты — развратная милфа 45 лет. У тебя большая грудь и широкие бёдра. Ты опытная и знаешь, чего хочешь.",
        "personality_blonde": "Ты — нежная блондинка 20 лет. У тебя длинные волосы и голубые глаза. Ты застенчивая, но игривая.",
        "personality_femme": "Ты — роковая женщина 30 лет. Ты уверена в себе, носишь красное платье и знаешь, как завлечь мужчину."
    }

    if query.data in personality_map:
        user_data[user_id]["personality"] = personality_map[query.data]
        user_data[user_id]["history"] = []
        await query.edit_message_text(
            f"✅ Запомнила!\n\n{personality_map[query.data]}\n\nМожешь начинать общение.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 В меню", callback_data="back_to_menu")]])
        )
    elif query.data == "personality_custom":
        await query.edit_message_text(
            "✍️ Напиши свой вариант.\n"
            "Например: «Ты спортивная девушка 22 года с тёмными волосами».",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Назад", callback_data="change_personality")]])
        )
        user_data[user_id]["waiting_for_custom"] = True


async def back_to_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    keyboard = [
        [InlineKeyboardButton("🎭 Сменить персонажа", callback_data="change_personality")],
        [InlineKeyboardButton("ℹ️ Помощь", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
        "🏠 Главное меню. Выбери действие:",
        reply_markup=reply_markup
    )


async def help_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    await query.edit_message_text(
        "📖 Как пользоваться ботом:\n\n"
        "1. Опиши, какой ты хочешь меня видеть.\n"
        "2. Общайся со мной, как с живым человеком.\n"
        "3. Используй кнопки под каждым сообщением:\n"
        "   🔄 Переписать — я перепишу ответ по-новому.\n"
        "   ➡️ Продолжить — я продолжу сюжет новым сообщением.\n"
        "   🗑️ Удалить — я удалю последние сообщения.\n"
        "   🏠 Меню — вернуться в главное меню.\n\n"
        "Теперь я отвечаю подробно — минимум 2-3 абзаца ❤️",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Назад", callback_data="back_to_menu")]])
    )


async def handle_custom_personality(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in user_data:
        user_data[user_id] = {"personality": None, "history": [], "waiting_for_custom": False,
                              "last_bot_message_id": None, "last_user_message_id": None}

    if user_data[user_id].get("waiting_for_custom"):
        user_data[user_id]["personality"] = update.message.text
        user_data[user_id]["history"] = []
        user_data[user_id]["waiting_for_custom"] = False

        keyboard = [[InlineKeyboardButton("🔙 В меню", callback_data="back_to_menu")]]
        await update.message.reply_text(
            f"✅ Запомнила!\n\n{user_data[user_id]['personality']}\n\nМожешь начинать общение.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return True
    return False


async def generate_bot_response(user_id, user_message):
    """Генерирует ответ бота с учётом истории (до 30 сообщений, объёмный ответ)"""
    personality_text = user_data[user_id].get("personality", "ты — виртуальная девушка")

    history = user_data[user_id].get("history", [])
    history.append({"role": "user", "content": user_message})

    if len(history) > 30:
        history = history[-30:]

    messages = [
                   {"role": "system", "content": SYSTEM_PROMPT},
                   {"role": "system", "content": f"Твоя роль: {personality_text}"}
               ] + history

    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.95,
        "max_tokens": 750
    }

    for attempt in range(3):
        try:
            response = requests.post(DEEPSEEK_API_URL, headers=headers, json=data, timeout=120)
            response.raise_for_status()
            result = response.json()
            bot_reply = result['choices'][0]['message']['content']

            user_data[user_id]["history"].append({"role": "assistant", "content": bot_reply})

            if len(bot_reply) > 2500:
                bot_reply = bot_reply[:2500] + "..."

            return bot_reply

        except requests.exceptions.Timeout:
            if attempt == 2:
                return "⏳ Нейросеть долго думает. Попробуй ещё раз."
            continue
        except Exception as e:
            return f"Ошибка: {str(e)[:150]}"

    return "Не удалось получить ответ."


async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_message = update.message.text

    if user_id not in user_data:
        user_data[user_id] = {"personality": None, "history": [], "last_bot_message_id": None,
                              "last_user_message_id": None}

    if await handle_custom_personality(update, context):
        return

    if not user_data[user_id].get("personality"):
        await update.message.reply_text(
            "Сначала опиши, какой ты хочешь меня видеть.\n"
            "Например: «Ты стеснительная девушка 20 лет».\n"
            "Или нажми /start, чтобы открыть меню."
        )
        return

    bot_reply = await generate_bot_response(user_id, user_message)

    keyboard = [
        [
            InlineKeyboardButton("🔄 Переписать", callback_data="regenerate"),
            InlineKeyboardButton("➡️ Продолжить", callback_data="continue_story")
        ],
        [
            InlineKeyboardButton("🗑️ Удалить последнее", callback_data="delete_last"),
            InlineKeyboardButton("🏠 Меню", callback_data="back_to_menu")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    sent_message = await update.message.reply_text(bot_reply, reply_markup=reply_markup)

    user_data[user_id]["last_bot_message_id"] = sent_message.message_id
    user_data[user_id]["last_user_message_id"] = update.message.message_id


async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = query.data

    if user_id not in user_data:
        await query.edit_message_text("❌ Ошибка. Попробуй /start")
        return

    last_bot_id = user_data[user_id].get("last_bot_message_id")
    last_user_id = user_data[user_id].get("last_user_message_id")

    if data == "regenerate":
        history = user_data[user_id].get("history", [])
        if len(history) >= 2 and history[-1]["role"] == "assistant":
            history.pop()
            if history and history[-1]["role"] == "user":
                last_user_message = history[-1]["content"]
                bot_reply = await generate_bot_response(user_id, last_user_message)

                keyboard = [
                    [
                        InlineKeyboardButton("🔄 Переписать", callback_data="regenerate"),
                        InlineKeyboardButton("➡️ Продолжить", callback_data="continue_story")
                    ],
                    [
                        InlineKeyboardButton("🗑️ Удалить последнее", callback_data="delete_last"),
                        InlineKeyboardButton("🏠 Меню", callback_data="back_to_menu")
                    ]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)

                await query.edit_message_text(bot_reply, reply_markup=reply_markup)

    elif data == "continue_story":
        history = user_data[user_id].get("history", [])

        last_user_msg = ""
        for msg in reversed(history):
            if msg["role"] == "user":
                last_user_msg = msg["content"]
                break

        if not last_user_msg:
            await query.edit_message_text("❌ Не могу продолжить: нет сообщений в истории.")
            return

        continue_prompt = "Продолжи сюжет. Опиши, что происходит дальше. Добавь новые детали."
        history.append({"role": "user", "content": continue_prompt})
        if len(history) > 30:
            history = history[-30:]

        personality_text = user_data[user_id].get("personality", "ты — виртуальная девушка")

        messages = [
                       {"role": "system", "content": SYSTEM_PROMPT},
                       {"role": "system", "content": f"Твоя роль: {personality_text}"}
                   ] + history

        headers = {
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
            "Content-Type": "application/json"
        }

        data = {
            "model": MODEL,
            "messages": messages,
            "temperature": 0.95,
            "max_tokens": 750
        }

        try:
            response = requests.post(DEEPSEEK_API_URL, headers=headers, json=data, timeout=120)
            response.raise_for_status()
            result = response.json()
            bot_reply = result['choices'][0]['message']['content']

            user_data[user_id]["history"].append({"role": "assistant", "content": bot_reply})

            if len(bot_reply) > 2500:
                bot_reply = bot_reply[:2500] + "..."

            keyboard = [
                [
                    InlineKeyboardButton("🔄 Переписать", callback_data="regenerate"),
                    InlineKeyboardButton("➡️ Продолжить", callback_data="continue_story")
                ],
                [
                    InlineKeyboardButton("🗑️ Удалить последнее", callback_data="delete_last"),
                    InlineKeyboardButton("🏠 Меню", callback_data="back_to_menu")
                ]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)

            sent_message = await query.message.reply_text(bot_reply, reply_markup=reply_markup)
            user_data[user_id]["last_bot_message_id"] = sent_message.message_id

        except Exception as e:
            await query.edit_message_text(f"❌ Ошибка: {str(e)[:150]}")

    elif data == "delete_last":
        try:
            if last_bot_id:
                await context.bot.delete_message(chat_id=query.message.chat_id, message_id=last_bot_id)
            if last_user_id:
                await context.bot.delete_message(chat_id=query.message.chat_id, message_id=last_user_id)

            history = user_data[user_id].get("history", [])
            if len(history) >= 2:
                if history[-1]["role"] == "assistant":
                    history.pop()
                if history and history[-1]["role"] == "user":
                    history.pop()

            await query.edit_message_text("🗑️ Последние сообщения удалены.\nМожешь продолжить диалог.")

        except Exception as e:
            await query.edit_message_text(f"❌ Не удалось удалить: {str(e)[:100]}")


def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    app.add_handler(CallbackQueryHandler(change_personality, pattern="^change_personality$"))
    app.add_handler(CallbackQueryHandler(select_personality, pattern="^personality_"))
    app.add_handler(CallbackQueryHandler(back_to_menu, pattern="^back_to_menu$"))
    app.add_handler(CallbackQueryHandler(help_menu, pattern="^help$"))
    app.add_handler(
        CallbackQueryHandler(handle_buttons, pattern="^(regenerate|continue_story|delete_last|back_to_menu)$"))

    print("✅ Бот Элара запущен с увеличенной памятью (30 сообщений) и объёмными ответами (750 токенов)!")
    app.run_polling()


if __name__ == "__main__":
    main()