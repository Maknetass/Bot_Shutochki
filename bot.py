import logging
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from config import BOT_TOKEN
from repository import UserRepository
from service import BotService
from constants import Messages, KEYBOARD_MAIN, BUTTON_TEXTS, KEYBOARD_SAVE

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Инициализация репозитория и сервиса
repository = UserRepository()
service = BotService(repository)

# Создание клавиатур
reply_markup_main = ReplyKeyboardMarkup(KEYBOARD_MAIN, resize_keyboard=True)
reply_markup_save = ReplyKeyboardMarkup(KEYBOARD_SAVE, resize_keyboard=True)


# Обработчики команд
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    try:
        user = update.message.from_user
        logger.info(f"Пользователь {user.id} запустил бота")

        # Регистрируем пользователя
        user_data = {
            'user_id': user.id,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name
        }
        await service.register_user(user_data)

        welcome_text = Messages.START.format(user_name=user.first_name)
        await update.message.reply_text(welcome_text, reply_markup=reply_markup_main)
        logger.info(f"Приветствие отправлено пользователю {user.id}")

    except Exception as e:
        logger.error(f"Ошибка в обработчике start: {e}")
        await update.message.reply_text(Messages.ERROR)


async def joke_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /joke - случайная шутка + котик"""
    try:
        user_id = update.message.from_user.id
        logger.info(f"Пользователь {user_id} запросил случайную шутку с котиком")

        await update.message.reply_text(Messages.SEARCHING_JOKE)
        result = await service.get_random_joke_with_cat(user_id)

        if result["success"]:
            # Отправляем текстовое сообщение со шуткой
            await update.message.reply_text(result["message"])

            # Если есть котик, отправляем фото
            if result.get("has_cat") and result.get("cat_url"):
                try:
                    await update.message.reply_photo(result["cat_url"])
                except Exception as e:
                    logger.error(f"Ошибка отправки котика: {e}")
                    await update.message.reply_text(
                        "🐱 Не удалось отправить котика, но вот ссылка: " + result["cat_url"])

            # Предлагаем сохранить
            await update.message.reply_text(
                "💾 Хотите сохранить шутку или котика?",
                reply_markup=reply_markup_save
            )
        else:
            await update.message.reply_text(result["message"], reply_markup=reply_markup_main)

        logger.info(f"Случайная шутка с котиком отправлена пользователю {user_id}")

    except Exception as e:
        logger.error(f"Ошибка в обработчике joke_command: {e}")
        await update.message.reply_text(Messages.ERROR, reply_markup=reply_markup_main)


async def it_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /it - IT шутка + котик"""
    try:
        user_id = update.message.from_user.id
        logger.info(f"Пользователь {user_id} запросил IT шутку с котиком")

        await update.message.reply_text(Messages.SEARCHING_IT_JOKE)
        result = await service.get_it_joke_with_cat(user_id)

        if result["success"]:
            await update.message.reply_text(result["message"])

            if result.get("has_cat") and result.get("cat_url"):
                try:
                    await update.message.reply_photo(result["cat_url"])
                except Exception as e:
                    logger.error(f"Ошибка отправки котика: {e}")
                    await update.message.reply_text(
                        "🐱 Не удалось отправить котика, но вот ссылка: " + result["cat_url"])

            await update.message.reply_text(
                "💾 Хотите сохранить шутку или котика?",
                reply_markup=reply_markup_save
            )
        else:
            await update.message.reply_text(result["message"], reply_markup=reply_markup_main)

        logger.info(f"IT шутка с котиком отправлена пользователю {user_id}")

    except Exception as e:
        logger.error(f"Ошибка в обработчике it_command: {e}")
        await update.message.reply_text(Messages.ERROR, reply_markup=reply_markup_main)


async def any_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /any - шутка на любую тему + котик"""
    try:
        user_id = update.message.from_user.id
        logger.info(f"Пользователь {user_id} запросил шутку на любую тему с котиком")

        await update.message.reply_text(Messages.SEARCHING_ANY_JOKE)
        result = await service.get_any_joke_with_cat(user_id)

        if result["success"]:
            await update.message.reply_text(result["message"])

            if result.get("has_cat") and result.get("cat_url"):
                try:
                    await update.message.reply_photo(result["cat_url"])
                except Exception as e:
                    logger.error(f"Ошибка отправки котика: {e}")
                    await update.message.reply_text(
                        "🐱 Не удалось отправить котика, но вот ссылка: " + result["cat_url"])

            await update.message.reply_text(
                "💾 Хотите сохранить шутку или котика?",
                reply_markup=reply_markup_save
            )
        else:
            await update.message.reply_text(result["message"], reply_markup=reply_markup_main)

        logger.info(f"Шутка на любую тему с котиком отправлена пользователю {user_id}")

    except Exception as e:
        logger.error(f"Ошибка в обработчике any_command: {e}")
        await update.message.reply_text(Messages.ERROR, reply_markup=reply_markup_main)


async def cat_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /cat - только котик"""
    try:
        user_id = update.message.from_user.id
        logger.info(f"Пользователь {user_id} запросил только котика")

        await update.message.reply_text(Messages.SEARCHING_CAT)
        result = await service.get_only_cat(user_id)

        if result["success"] and result.get("has_cat") and result.get("cat_url"):
            await update.message.reply_text(result["message"])
            try:
                await update.message.reply_photo(result["cat_url"])
            except Exception as e:
                logger.error(f"Ошибка отправки котика: {e}")
                await update.message.reply_text("🐱 Не удалось отправить котика, но вот ссылка: " + result["cat_url"])

            await update.message.reply_text(
                "💾 Хотите сохранить этого котика?",
                reply_markup=reply_markup_save
            )
        else:
            await update.message.reply_text(result["message"], reply_markup=reply_markup_main)

        logger.info(f"Котик отправлен пользователю {user_id}")

    except Exception as e:
        logger.error(f"Ошибка в обработчике cat_command: {e}")
        await update.message.reply_text(Messages.ERROR, reply_markup=reply_markup_main)


async def saved_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /saved - сохраненные материалы"""
    try:
        user_id = update.message.from_user.id
        logger.info(f"Пользователь {user_id} запросил сохраненные материалы")

        result = await service.get_saved_content(user_id)
        await update.message.reply_text(result["message"], reply_markup=reply_markup_main)

        # Если есть сохраненные котики, показываем последнего
        if result.get("saved_cats"):
            last_cat = result["saved_cats"][0]
            try:
                await update.message.reply_photo(last_cat['url'], caption="🐱 Последний сохраненный котик")
            except Exception as e:
                logger.error(f"Ошибка отправки сохраненного котика: {e}")

        logger.info(f"Сохраненные материалы отправлены пользователю {user_id}")

    except Exception as e:
        logger.error(f"Ошибка в обработчике saved_command: {e}")
        await update.message.reply_text(Messages.ERROR, reply_markup=reply_markup_main)


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /stats - статистика"""
    try:
        user_id = update.message.from_user.id
        logger.info(f"Пользователь {user_id} запросил статистику")

        result = await service.get_user_stats(user_id)
        await update.message.reply_text(result["message"], reply_markup=reply_markup_main)
        logger.info(f"Статистика отправлена пользователю {user_id}")

    except Exception as e:
        logger.error(f"Ошибка в обработчике stats_command: {e}")
        await update.message.reply_text(Messages.ERROR, reply_markup=reply_markup_main)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    try:
        user_id = update.message.from_user.id
        logger.info(f"Пользователь {user_id} запросил помощь")

        await update.message.reply_text(Messages.HELP, reply_markup=reply_markup_main)
        logger.info(f"Справка отправлена пользователю {user_id}")

    except Exception as e:
        logger.error(f"Ошибка в обработчике help_command: {e}")
        await update.message.reply_text(Messages.ERROR, reply_markup=reply_markup_main)


# Обработчики кнопок
async def handle_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатий на кнопки"""
    try:
        text = update.message.text
        user_id = update.message.from_user.id
        logger.info(f"Пользователь {user_id} нажал кнопку: {text}")

        if text == BUTTON_TEXTS["RANDOM_JOKE"]:
            await joke_command(update, context)
        elif text == BUTTON_TEXTS["IT_JOKE"]:
            await it_command(update, context)
        elif text == BUTTON_TEXTS["ANY_JOKE"]:
            await any_command(update, context)
        elif text == BUTTON_TEXTS["ONLY_CAT"]:
            await cat_command(update, context)
        elif text == BUTTON_TEXTS["SAVED"]:
            await saved_command(update, context)
        elif text == BUTTON_TEXTS["STATS"]:
            await stats_command(update, context)
        elif text == BUTTON_TEXTS["SAVE_JOKE"]:
            result = await service.save_current_joke(user_id)
            await update.message.reply_text(result["message"], reply_markup=reply_markup_main)
        elif text == BUTTON_TEXTS["SAVE_CAT"]:
            result = await service.save_current_cat(user_id)
            await update.message.reply_text(result["message"], reply_markup=reply_markup_main)
        elif text == BUTTON_TEXTS["BACK"]:
            await update.message.reply_text("🔙 Возвращаемся в главное меню", reply_markup=reply_markup_main)

    except Exception as e:
        logger.error(f"Ошибка в обработчике кнопок: {e}")
        await update.message.reply_text(Messages.ERROR, reply_markup=reply_markup_main)


# Обработчик текстовых сообщений
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений"""
    try:
        user_id = update.message.from_user.id
        text = update.message.text
        logger.info(f"Пользователь {user_id} отправил сообщение: {text}")

        # Если сообщение не команда и не кнопка, отправляем случайную шутку с котиком
        await joke_command(update, context)

    except Exception as e:
        logger.error(f"Ошибка в обработчике текстовых сообщений: {e}")
        await update.message.reply_text(Messages.ERROR, reply_markup=reply_markup_main)


def main():
    """Основная функция запуска бота"""
    try:
        application = Application.builder().token(BOT_TOKEN).build()

        # Регистрация обработчиков команд
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("joke", joke_command))
        application.add_handler(CommandHandler("it", it_command))
        application.add_handler(CommandHandler("any", any_command))
        application.add_handler(CommandHandler("cat", cat_command))
        application.add_handler(CommandHandler("saved", saved_command))
        application.add_handler(CommandHandler("stats", stats_command))
        application.add_handler(CommandHandler("help", help_command))

        # Обработчик кнопок
        application.add_handler(MessageHandler(
            filters.Text(list(BUTTON_TEXTS.values())),
            handle_button
        ))

        # Обработчик текстовых сообщений
        application.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        ))

        logger.info("🤖 Бот с шутками и котиками запущен! Нажмите Ctrl+C для остановки...")
        application.run_polling()

    except Exception as e:
        logger.error(f"Критическая ошибка при запуске бота: {e}")


if __name__ == '__main__':
    main()