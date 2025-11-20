import logging
import sqlite3
from typing import Optional, List, Dict, Any


class UserRepository:
    def __init__(self, db_path: str = "bot_data.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Инициализация базы данных"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY,
                        username TEXT,
                        first_name TEXT,
                        last_name TEXT,
                        jokes_requested INTEGER DEFAULT 0,
                        cats_requested INTEGER DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS saved_jokes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        joke_text_ru TEXT,
                        joke_text_en TEXT,
                        joke_type TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users (user_id)
                    )
                ''')
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS saved_cats (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        cat_url TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users (user_id)
                    )
                ''')
                conn.commit()
        except Exception as e:
            logging.error(f"Ошибка инициализации БД: {e}")

    def add_or_update_user(self, user_data: Dict[str, Any]) -> bool:
        """Добавление или обновление пользователя"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO users 
                    (user_id, username, first_name, last_name, jokes_requested, cats_requested)
                    VALUES (?, ?, ?, ?, 
                    COALESCE((SELECT jokes_requested FROM users WHERE user_id = ?), 0),
                    COALESCE((SELECT cats_requested FROM users WHERE user_id = ?), 0))
                ''', (
                    user_data['user_id'],
                    user_data.get('username'),
                    user_data.get('first_name'),
                    user_data.get('last_name'),
                    user_data['user_id'],
                    user_data['user_id']
                ))
                conn.commit()
                return True
        except Exception as e:
            logging.error(f"Ошибка добавления пользователя: {e}")
            return False

    def increment_jokes_count(self, user_id: int) -> bool:
        """Увеличение счетчика запрошенных шуток"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE users 
                    SET jokes_requested = jokes_requested + 1 
                    WHERE user_id = ?
                ''', (user_id,))
                conn.commit()
                return True
        except Exception as e:
            logging.error(f"Ошибка обновления счетчика шуток: {e}")
            return False

    def increment_cats_count(self, user_id: int) -> bool:
        """Увеличение счетчика запрошенных котиков"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE users 
                    SET cats_requested = cats_requested + 1 
                    WHERE user_id = ?
                ''', (user_id,))
                conn.commit()
                return True
        except Exception as e:
            logging.error(f"Ошибка обновления счетчика котиков: {e}")
            return False

    def save_joke(self, user_id: int, joke_ru: str, joke_en: str, joke_type: str) -> bool:
        """Сохранение шутки"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                # Проверяем, не сохранена ли уже эта шутка
                cursor.execute('''
                    SELECT id FROM saved_jokes 
                    WHERE user_id = ? AND joke_text_ru = ? AND joke_text_en = ?
                ''', (user_id, joke_ru, joke_en))
                if cursor.fetchone():
                    return False  # Уже сохранена

                cursor.execute('''
                    INSERT INTO saved_jokes (user_id, joke_text_ru, joke_text_en, joke_type)
                    VALUES (?, ?, ?, ?)
                ''', (user_id, joke_ru, joke_en, joke_type))
                conn.commit()
                return True
        except Exception as e:
            logging.error(f"Ошибка сохранения шутки: {e}")
            return False

    def save_cat(self, user_id: int, cat_url: str) -> bool:
        """Сохранение котика"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                # Проверяем, не сохранен ли уже этот котик
                cursor.execute('''
                    SELECT id FROM saved_cats 
                    WHERE user_id = ? AND cat_url = ?
                ''', (user_id, cat_url))
                if cursor.fetchone():
                    return False  # Уже сохранен

                cursor.execute('''
                    INSERT INTO saved_cats (user_id, cat_url)
                    VALUES (?, ?)
                ''', (user_id, cat_url))
                conn.commit()
                return True
        except Exception as e:
            logging.error(f"Ошибка сохранения котика: {e}")
            return False

    def get_saved_jokes(self, user_id: int) -> List[Dict[str, Any]]:
        """Получение сохраненных шуток"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT joke_text_ru, joke_text_en, joke_type, created_at
                    FROM saved_jokes 
                    WHERE user_id = ?
                    ORDER BY created_at DESC
                ''', (user_id,))
                results = cursor.fetchall()
                return [
                    {
                        'joke_ru': row[0],
                        'joke_en': row[1],
                        'type': row[2],
                        'created_at': row[3]
                    }
                    for row in results
                ]
        except Exception as e:
            logging.error(f"Ошибка получения сохраненных шуток: {e}")
            return []

    def get_saved_cats(self, user_id: int) -> List[Dict[str, Any]]:
        """Получение сохраненных котиков"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT cat_url, created_at
                    FROM saved_cats 
                    WHERE user_id = ?
                    ORDER BY created_at DESC
                ''', (user_id,))
                results = cursor.fetchall()
                return [
                    {
                        'url': row[0],
                        'created_at': row[1]
                    }
                    for row in results
                ]
        except Exception as e:
            logging.error(f"Ошибка получения сохраненных котиков: {e}")
            return []

    def get_user_stats(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Получение статистики пользователя"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT user_id, username, first_name, jokes_requested, cats_requested
                    FROM users WHERE user_id = ?
                ''', (user_id,))
                user_result = cursor.fetchone()

                if not user_result:
                    return None

                # Считаем сохраненные шутки и котики
                cursor.execute('SELECT COUNT(*) FROM saved_jokes WHERE user_id = ?', (user_id,))
                saved_jokes_count = cursor.fetchone()[0]

                cursor.execute('SELECT COUNT(*) FROM saved_cats WHERE user_id = ?', (user_id,))
                saved_cats_count = cursor.fetchone()[0]

                return {
                    'user_id': user_result[0],
                    'username': user_result[1],
                    'first_name': user_result[2],
                    'jokes_requested': user_result[3],
                    'cats_requested': user_result[4],
                    'saved_jokes': saved_jokes_count,
                    'saved_cats': saved_cats_count
                }
        except Exception as e:
            logging.error(f"Ошибка получения статистики пользователя: {e}")
            return None