# Тексты сообщений
class Messages:
    START = """
🤖 Привет, {user_name}! Я бот-шутник! 🎭

🎯 **Новые возможности:**
• Шутки на русском И английском
• Случайные котики 🐱
• Сохранение понравившихся шуток и котиков

🎭 **Доступные категории:**
• Случайные шутки + котик
• Шутки про IT + котик  
• Шутки на разные темы + котик
• Только котик 😺

Все шутки показываются на двух языках! 🇷🇺🇺🇸
    """

    HELP = """
📚 **Доступные команды:**

/start - Начать общение
/joke - Случайная шутка + котик
/it - Шутки про IT + котик
/any - Шутки на разные темы + котик
/cat - Только котик
/saved - Показать сохраненное
/stats - Статистика
/help - Помощь

💾 **Сохранение:**
Просто нажмите кнопку "💾 Сохранить" под понравившейся шуткой или котиком!

🐱 **Котики:**
Каждая шутка сопровождается случайным котиком!
    """

    SEARCHING_JOKE = "🔄 Ищу шутку..."
    SEARCHING_IT_JOKE = "💻 Ищу шутку про программирование..."
    SEARCHING_ANY_JOKE = "😊 Ищу шутку на случайную тему..."
    SEARCHING_CAT = "🐱 Ищу котика..."
    NO_JOKE_FOUND = "😔 Не удалось получить шутку. Попробуйте позже!"
    NO_CAT_FOUND = "😔 Не удалось найти котика. Попробуйте позже!"

    STATS = """
📊 **Ваша статистика:**

👤 Пользователь: {first_name}
🆔 ID: {user_id}
📨 Запрошено шуток: {jokes_count}
💾 Сохранено шуток: {saved_jokes}
🐱 Сохранено котиков: {saved_cats}
    """

    SAVED_ITEMS = """
💾 **Ваши сохраненные материалы:**

{content}
    """

    NOTHING_SAVED = "💾 У вас пока нет сохраненных шуток или котиков."

    ERROR = "❌ Произошла ошибка. Пожалуйста, попробуйте позже."
    SAVED_SUCCESS = "✅ Успешно сохранено!"
    ALREADY_SAVED = "⚠️ Этот материал уже сохранен!"


# Клавиатуры
KEYBOARD_MAIN = [
    ["🎭 Случайная шутка", "💻 Про IT"],
    ["😊 Разные темы", "🐱 Только котик"],
    ["💾 Сохраненное", "📊 Статистика"]
]

KEYBOARD_SAVE = [
    ["💾 Сохранить шутку", "💾 Сохранить котика"],
    ["🔙 Назад"]
]

BUTTON_TEXTS = {
    "RANDOM_JOKE": "🎭 Случайная шутка",
    "IT_JOKE": "💻 Про IT",
    "ANY_JOKE": "😊 Разные темы",
    "ONLY_CAT": "🐱 Только котик",
    "SAVED": "💾 Сохраненное",
    "STATS": "📊 Статистика",
    "SAVE_JOKE": "💾 Сохранить шутку",
    "SAVE_CAT": "💾 Сохранить котика",
    "BACK": "🔙 Назад"
}

# API конфигурации
JOKE_APIS = [
    {
        'name': 'Official Joke API',
        'url': 'https://official-joke-api.appspot.com/random_joke',
        'parser': lambda data: {
            'setup': data.get('setup', ''),
            'punchline': data.get('punchline', ''),
            'joke': f"{data.get('setup', '')}\n\n...{data.get('punchline', '')}" if data.get('setup') else None
        }
    },
    {
        'name': 'JokeAPI Programming',
        'url': 'https://v2.jokeapi.dev/joke/Programming?type=twopart',
        'parser': lambda data: {
            'setup': data.get('setup', ''),
            'punchline': data.get('delivery', ''),
            'joke': f"{data.get('setup', '')}\n\n...{data.get('delivery', '')}" if data.get('setup') else data.get(
                'joke', None)
        }
    },
    {
        'name': 'JokeAPI Any',
        'url': 'https://v2.jokeapi.dev/joke/Any?type=twopart',
        'parser': lambda data: {
            'setup': data.get('setup', ''),
            'punchline': data.get('delivery', ''),
            'joke': f"{data.get('setup', '')}\n\n...{data.get('delivery', '')}" if data.get('setup') else data.get(
                'joke', None)
        }
    }
]