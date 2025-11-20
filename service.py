import logging
import random
import aiohttp
from typing import Optional, Dict, Any
from repository import UserRepository
from constants import JOKE_APIS, Messages
from config import TRANSLATE_API_URL, CAT_API_URL, CAT_API_BACKUP


class BotService:
    def __init__(self, repository: UserRepository):
        self.repository = repository
        self.logger = logging.getLogger(__name__)
        self.user_sessions = {}  # Для хранения последних шуток и котиков по пользователям

    async def _translate_to_russian(self, text: str) -> str:
        """Перевод текста на русский"""
        try:
            timeout = aiohttp.ClientTimeout(total=10)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                params = {
                    'q': text,
                    'langpair': 'en|ru'
                }
                async with session.get(TRANSLATE_API_URL, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        translated_text = data['responseData']['translatedText']
                        return translated_text
                    else:
                        self.logger.warning(f"Ошибка перевода: статус {response.status}")
                        return text
        except Exception as e:
            self.logger.error(f"Ошибка перевода: {e}")
            return text

    async def _get_joke_from_api(self, api_config: Dict[str, Any]) -> Optional[Dict[str, str]]:
        """Получение шутки из API"""
        try:
            timeout = aiohttp.ClientTimeout(total=10)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(api_config['url']) as response:
                    if response.status == 200:
                        data = await response.json()
                        joke_data = api_config['parser'](data)
                        if joke_data and joke_data.get('joke'):
                            joke_en = joke_data['joke']
                            joke_ru = await self._translate_to_russian(joke_en)
                            return {
                                'en': joke_en,
                                'ru': joke_ru,
                                'setup': joke_data.get('setup', ''),
                                'punchline': joke_data.get('punchline', '')
                            }
                    else:
                        self.logger.error(f"API {api_config['name']} вернул статус {response.status}")
                        return None
        except Exception as e:
            self.logger.error(f"Ошибка при обращении к {api_config['name']}: {e}")
            return None

    async def _get_random_cat(self) -> Optional[str]:
        """Получение случайного котика"""
        try:
            timeout = aiohttp.ClientTimeout(total=10)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                # Пробуем основной API
                async with session.get(CAT_API_URL) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data and len(data) > 0:
                            return data[0]['url']

                # Пробуем резервный API
                async with session.get(CAT_API_BACKUP) as response:
                    if response.status == 200:
                        data = await response.json()
                        return f"https://cataas.com{data['url']}"

                return None
        except Exception as e:
            self.logger.error(f"Ошибка получения котика: {e}")
            return None

    def _store_user_session(self, user_id: int, joke: Dict[str, str] = None, cat_url: str = None):
        """Сохранение последней шутки и котика для пользователя"""
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {}

        if joke:
            self.user_sessions[user_id]['last_joke'] = joke
        if cat_url:
            self.user_sessions[user_id]['last_cat'] = cat_url

    def _get_user_session(self, user_id: int) -> Dict[str, Any]:
        """Получение сессии пользователя"""
        return self.user_sessions.get(user_id, {})

    async def get_random_joke_with_cat(self, user_id: int) -> Dict[str, Any]:
        """Получение случайной шутки с котиком"""
        try:
            self.repository.increment_jokes_count(user_id)
            self.repository.increment_cats_count(user_id)

            apis_to_try = random.sample(JOKE_APIS, len(JOKE_APIS))
            joke = None

            for api_config in apis_to_try:
                joke = await self._get_joke_from_api(api_config)
                if joke:
                    break

            cat_url = await self._get_random_cat()

            # Сохраняем в сессию для возможности сохранения
            self._store_user_session(user_id, joke, cat_url)

            if joke and cat_url:
                message = f"🎭 **Шутка на русском:**\n{joke['ru']}\n\n" \
                          f"🇺🇸 **English version:**\n{joke['en']}\n\n" \
                          f"🐱 **А вот и котик!**"
                return {
                    "success": True,
                    "joke": joke,
                    "cat_url": cat_url,
                    "message": message,
                    "has_joke": True,
                    "has_cat": True
                }
            elif joke:
                message = f"🎭 **Шутка на русском:**\n{joke['ru']}\n\n" \
                          f"🇺🇸 **English version:**\n{joke['en']}\n\n" \
                          f"😔 Не удалось найти котика"
                return {
                    "success": True,
                    "joke": joke,
                    "cat_url": None,
                    "message": message,
                    "has_joke": True,
                    "has_cat": False
                }
            else:
                return {"success": False, "message": Messages.NO_JOKE_FOUND}

        except Exception as e:
            self.logger.error(f"Ошибка получения шутки с котиком: {e}")
            return {"success": False, "message": Messages.ERROR}

    async def get_only_cat(self, user_id: int) -> Dict[str, Any]:
        """Получение только котика"""
        try:
            self.repository.increment_cats_count(user_id)

            cat_url = await self._get_random_cat()
            self._store_user_session(user_id, cat_url=cat_url)

            if cat_url:
                return {
                    "success": True,
                    "cat_url": cat_url,
                    "message": "🐱 **Вот ваш котик!**",
                    "has_joke": False,
                    "has_cat": True
                }
            else:
                return {"success": False, "message": Messages.NO_CAT_FOUND}

        except Exception as e:
            self.logger.error(f"Ошибка получения котика: {e}")
            return {"success": False, "message": Messages.ERROR}

    async def save_current_joke(self, user_id: int) -> Dict[str, Any]:
        """Сохранение текущей шутки"""
        try:
            session = self._get_user_session(user_id)
            joke = session.get('last_joke')

            if not joke:
                return {"success": False, "message": "❌ Нет текущей шутки для сохранения"}

            saved = self.repository.save_joke(user_id, joke['ru'], joke['en'], "random")

            if saved:
                return {"success": True, "message": Messages.SAVED_SUCCESS}
            else:
                return {"success": False, "message": Messages.ALREADY_SAVED}

        except Exception as e:
            self.logger.error(f"Ошибка сохранения шутки: {e}")
            return {"success": False, "message": Messages.ERROR}

    async def save_current_cat(self, user_id: int) -> Dict[str, Any]:
        """Сохранение текущего котика"""
        try:
            session = self._get_user_session(user_id)
            cat_url = session.get('last_cat')

            if not cat_url:
                return {"success": False, "message": "❌ Нет текущего котика для сохранения"}

            saved = self.repository.save_cat(user_id, cat_url)

            if saved:
                return {"success": True, "message": Messages.SAVED_SUCCESS}
            else:
                return {"success": False, "message": Messages.ALREADY_SAVED}

        except Exception as e:
            self.logger.error(f"Ошибка сохранения котика: {e}")
            return {"success": False, "message": Messages.ERROR}

    async def get_saved_content(self, user_id: int) -> Dict[str, Any]:
        """Получение сохраненного контента"""
        try:
            saved_jokes = self.repository.get_saved_jokes(user_id)
            saved_cats = self.repository.get_saved_cats(user_id)

            if not saved_jokes and not saved_cats:
                return {"success": True, "message": Messages.NOTHING_SAVED}

            content = ""

            if saved_jokes:
                content += "📝 **Сохраненные шутки:**\n\n"
                for i, joke in enumerate(saved_jokes[:5], 1):  # Показываем первые 5
                    content += f"{i}. {joke['joke_ru'][:100]}...\n\n"

            if saved_cats:
                content += "🐱 **Сохраненные котики:**\n\n"
                for i, cat in enumerate(saved_cats[:5], 1):  # Показываем первые 5
                    content += f"{i}. {cat['url']}\n\n"

            if len(saved_jokes) > 5 or len(saved_cats) > 5:
                content += f"💾 И еще {max(0, len(saved_jokes) - 5) + max(0, len(saved_cats) - 5)} элементов..."

            return {
                "success": True,
                "message": Messages.SAVED_ITEMS.format(content=content),
                "saved_jokes": saved_jokes,
                "saved_cats": saved_cats
            }

        except Exception as e:
            self.logger.error(f"Ошибка получения сохраненного контента: {e}")
            return {"success": False, "message": Messages.ERROR}

    # Остальные методы остаются похожими, но добавляем котиков
    async def get_it_joke_with_cat(self, user_id: int) -> Dict[str, Any]:
        """Получение IT шутки с котиком"""
        try:
            self.repository.increment_jokes_count(user_id)
            self.repository.increment_cats_count(user_id)

            api_config = {
                'name': 'JokeAPI Programming',
                'url': 'https://v2.jokeapi.dev/joke/Programming?type=twopart',
                'parser': lambda data: {
                    'setup': data.get('setup', ''),
                    'punchline': data.get('delivery', ''),
                    'joke': f"{data.get('setup', '')}\n\n...{data.get('delivery', '')}" if data.get(
                        'setup') else data.get('joke', None)
                }
            }

            joke = await self._get_joke_from_api(api_config)
            cat_url = await self._get_random_cat()

            self._store_user_session(user_id, joke, cat_url)

            if joke and cat_url:
                message = f"💻 **IT шутка на русском:**\n{joke['ru']}\n\n" \
                          f"🇺🇸 **English version:**\n{joke['en']}\n\n" \
                          f"🐱 **А вот и котик!**"
                return {
                    "success": True,
                    "joke": joke,
                    "cat_url": cat_url,
                    "message": message,
                    "has_joke": True,
                    "has_cat": True
                }
            elif joke:
                # Если не нашли IT шутку, пробуем случайную
                return await self.get_random_joke_with_cat(user_id)
            else:
                return await self.get_random_joke_with_cat(user_id)

        except Exception as e:
            self.logger.error(f"Ошибка получения IT шутки: {e}")
            return await self.get_random_joke_with_cat(user_id)

    async def get_any_joke_with_cat(self, user_id: int) -> Dict[str, Any]:
        """Получение шутки на любую тему с котиком"""
        try:
            self.repository.increment_jokes_count(user_id)
            self.repository.increment_cats_count(user_id)

            api_config = {
                'name': 'JokeAPI Any',
                'url': 'https://v2.jokeapi.dev/joke/Any?type=twopart',
                'parser': lambda data: {
                    'setup': data.get('setup', ''),
                    'punchline': data.get('delivery', ''),
                    'joke': f"{data.get('setup', '')}\n\n...{data.get('delivery', '')}" if data.get(
                        'setup') else data.get('joke', None)
                }
            }

            joke = await self._get_joke_from_api(api_config)
            cat_url = await self._get_random_cat()

            self._store_user_session(user_id, joke, cat_url)

            if joke and cat_url:
                message = f"😊 **Шутка на русском:**\n{joke['ru']}\n\n" \
                          f"🇺🇸 **English version:**\n{joke['en']}\n\n" \
                          f"🐱 **А вот и котик!**"
                return {
                    "success": True,
                    "joke": joke,
                    "cat_url": cat_url,
                    "message": message,
                    "has_joke": True,
                    "has_cat": True
                }
            else:
                return await self.get_random_joke_with_cat(user_id)

        except Exception as e:
            self.logger.error(f"Ошибка получения шутки на любую тему: {e}")
            return await self.get_random_joke_with_cat(user_id)

    async def register_user(self, user_data: Dict[str, Any]) -> bool:
        """Регистрация пользователя"""
        try:
            return self.repository.add_or_update_user(user_data)
        except Exception as e:
            self.logger.error(f"Ошибка регистрации пользователя: {e}")
            return False

    async def get_user_stats(self, user_id: int) -> Dict[str, Any]:
        """Получение статистики пользователя"""
        try:
            stats = self.repository.get_user_stats(user_id)
            if stats:
                return {
                    "success": True,
                    "message": Messages.STATS.format(
                        first_name=stats['first_name'],
                        user_id=stats['user_id'],
                        jokes_count=stats['jokes_requested'],
                        saved_jokes=stats['saved_jokes'],
                        saved_cats=stats['saved_cats']
                    )
                }
            else:
                return {"success": False, "message": "❌ Статистика не найдена"}

        except Exception as e:
            self.logger.error(f"Ошибка получения статистики: {e}")
            return {"success": False, "message": Messages.ERROR}