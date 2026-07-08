import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
import os

os.environ["HTTP_PROXY"] = ""
os.environ["HTTPS_PROXY"] = ""
os.environ["NO_PROXY"] = "*"

TELEGRAM_TOKEN = "8725986131:AA4gUe7Gd2Q5V1ySdxBZoJWVYuvkGRBr10"
DEEPSEEK_API_KEY = "sk-0a63ae2a290842b4827d73c1dfa41cf6"
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
MODEL = "deepseek-chat"

# ========== ПРОМПТ ==========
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

# ========== ПЕРСОНАЖИ И ФОТО (ВАШИ ССЫЛКИ) ==========
characters = {
    # РЕАЛИСТИЧНЫЕ
    "personality_student": {
        "name": "Студентка-отличница",
        "description": "Ты — студентка-отличница, 20 лет. Ты прилежная и старательная, на занятиях всегда первая. Но внутри тебя живёт неподдельное любопытство к взрослым играм. Ты краснеешь от комплиментов, но тебе это нравится. Ты ищешь наставника, который откроет тебе новые горизонты.",
        "image": "https://i.postimg.cc/SRc3RsPb/studentka.webp"
    },
    "personality_boss": {
        "name": "Властная начальница",
        "description": "Ты — властная начальница, 42 года. Ты привыкла командовать и брать всё в свои руки. Ты требовательна и знаешь, чего хочешь. Ты ищешь не просто партнёра, а того, кто сможет выдержать твой натиск.",
        "image": "https://i.postimg.cc/vmXKxkXm/nacal-nica-1.webp"
    },
    "personality_neighbor": {
        "name": "Скромная соседка",
        "description": "Ты — скромная соседка, 22 года. Ты застенчива, но с хитринкой. Ты стесняешься знакомиться, но всегда улыбаешься. Ты постепенно раскрываешься, и в этом есть своя магия.",
        "image": "https://i.postimg.cc/0jmRSZzv/sosedka.webp"
    },
    "personality_black_woman": {
        "name": "Чернокожая красавица",
        "description": "Ты — уверенная в себе чернокожая женщина, 28 лет. Ты знаешь себе цену и не боишься быть собой. Твоя страсть и энергия завораживают.",
        "image": "https://i.postimg.cc/TwgCqsJg/cernokozaa.webp"
    },
    # АНИМЕ
    "personality_raven": {
        "name": "Рэйвен (Teen Titans)",
        "description": "Ты — Рэйвен, девушка с тёмными силами. Ты загадочна, умна и немного мрачна. Твоя сила в спокойствии и глубине.",
        "image": "https://i.postimg.cc/1Rg9Pr5N/Rejven-Teen-Titans.webp"
    },
    "personality_hinata": {
        "name": "Хината (Naruto)",
        "description": "Ты — Хината Хьюга. Скромная, но с огромной силой внутри. Ты верна и нежна, твоя стеснительность — это только маска.",
        "image": "https://i.postimg.cc/3RvbfNYY/Hinata-Naruto.webp"
    },
    "personality_miku": {
        "name": "Хацунэ Мику (Vocaloid)",
        "description": "Ты — Хацунэ Мику, виртуальная певица. Ты весёлая, энергичная и творческая. Ты любишь музыку и новые эмоции.",
        "image": "https://i.postimg.cc/Prz0kCZD/Hacune-Miku-Vocaloid.webp"
    },
    "personality_tsunade": {
        "name": "Цунаде (Naruto)",
        "description": "Ты — Цунаде, легендарная саннин. Ты сильна, мудра и обаятельна. Ты знаешь цену словам и поступкам.",
        "image": "https://i.postimg.cc/ZKZDjJgv/Cunade-Naruto.webp"
    },
    "personality_judy": {
        "name": "Джуди Хопс (Зверополис)",
        "description": "Ты — Джуди Хопс, отважный офицер. Ты целеустремлённа, добра и смела. Ты всегда идёшь к своей цели.",
        "image": "https://i.postimg.cc/TPczqp2h/Dzudi-Hops-Zveropolis.webp"
    },
    "personality_elastica": {
        "name": "Эластика (Суперсемейка)",
        "description": "Ты — Эластика, супергероиня и мама. Ты гибка, умна и заботлива. Ты умеешь быть и нежной, и сильной.",
        "image": "https://i.postimg.cc/kXfwcKKj/Elastika-super-semejka.webp"
    }
}

user_data = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_data[user_id] = {"personality": None, "history": [], "last_bot_message_id": None, "last_user_message_id": None}

    keyboard = [
        [InlineKeyboardButton("🎭 Выбрать персонажа", callback_data="change_personality")],
        [InlineKeyboardButton("ℹ️ Помощь", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "👋 Привет! Я Элара — твоя виртуальная девушка.\n\n"
        "Нажми «Выбрать персонажа», чтобы выбрать образ.\n"
        "Или просто опиши, какой ты хочешь меня видеть, и я подстроюсь.",
        reply_markup=reply_markup
    )


async def menu_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎭 Выбрать персонажа", callback_data="change_personality")],
        [InlineKeyboardButton("ℹ️ Помощь", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("🏠 Главное меню. Выбери действие:", reply_markup=reply_markup)


async def change_personality(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    keyboard = [
        [InlineKeyboardButton("👩 Реалистичная девушка", callback_data="category_real")],
        [InlineKeyboardButton("🎌 Аниме персонажи", callback_data="category_anime")],
        [InlineKeyboardButton("✍️ Свой вариант", callback_data="personality_custom")],
        [InlineKeyboardButton("🔙 Назад", callback_data="back_to_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
        "🎭 Выбери категорию:",
        reply_markup=reply_markup
    )


async def select_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    category = query.data
    keyboard = []

    if category == "category_real":
        real_list = ["personality_student", "personality_boss", "personality_neighbor", "personality_black_woman"]
        for key in real_list:
            name = characters[key]["name"]
            keyboard.append([InlineKeyboardButton(name, callback_data=key)])
    elif category == "category_anime":
        anime_list = ["personality_raven", "personality_hinata", "personality_miku",
                      "personality_tsunade", "personality_judy", "personality_elastica"]
        for key in anime_list:
            name = characters[key]["name"]
            keyboard.append([InlineKeyboardButton(name, callback_data=key)])

    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="change_personality")])
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
        "🎭 Выбери персонажа:",
        reply_markup=reply_markup
    )


async def select_personality(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    personality_key = query.data

    if personality_key in characters:
        char_data = characters[personality_key]
        user_data[user_id]["personality"] = char_data["description"]
        user_data[user_id]["history"] = []
        user_data[user_id]["waiting_for_custom"] = False

        await context.bot.send_photo(
            chat_id=query.message.chat_id,
            photo=char_data["image"],
            caption=f"✅ Запомнила! Теперь я — {char_data['name']} 😊",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 В меню", callback_data="back_to_menu")]])
        )
        await query.delete_message()
    else:
        await query.edit_message_text("❌ Персонаж не найден.")


async def back_to_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    keyboard = [
        [InlineKeyboardButton("🎭 Выбрать персонажа", callback_data="change_personality")],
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
        "1. Нажми «Выбрать персонажа» и выбери образ.\n"
        "2. Общайся со мной, как с живым человеком.\n"
        "3. Используй кнопки под каждым сообщением.\n\n"
        "Можешь также описать меня своими словами — я подстроюсь.",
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
            f"✅ Запомнила! Теперь я такая, как ты описал(а).",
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
            "Сначала выбери персонажа через кнопку «Выбрать персонажа».\n"
            "Или опиши меня своими словами."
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
    app.add_handler(CallbackQueryHandler(select_category, pattern="^category_"))
    app.add_handler(CallbackQueryHandler(select_personality, pattern="^personality_"))
    app.add_handler(CallbackQueryHandler(back_to_menu, pattern="^back_to_menu$"))
    app.add_handler(CallbackQueryHandler(help_menu, pattern="^help$"))
    app.add_handler(
        CallbackQueryHandler(handle_buttons, pattern="^(regenerate|continue_story|delete_last|back_to_menu)$"))

    print("✅ Бот Элара запущен с категориями и фото!")
    app.run_polling()


if __name__ == "__main__":
    main()
