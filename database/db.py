import aiosqlite
from datetime import datetime
from typing import Optional, List
from config.settings import DATABASE_PATH
import os

class Database:
    def __init__(self):
        self.db_path = DATABASE_PATH
        
    async def init_db(self):
        """Инициализация базы данных"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        async with aiosqlite.connect(self.db_path) as db:
            # Таблица пользователей
            await db.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT NOT NULL,
                    trade_url TEXT,
                    referrer_id INTEGER,
                    referral_count INTEGER DEFAULT 0,
                    skin_received INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (referrer_id) REFERENCES users (user_id)
                )
            ''')
            
            # Таблица рефералов
            await db.execute('''
                CREATE TABLE IF NOT EXISTS referrals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    referrer_id INTEGER NOT NULL,
                    referred_id INTEGER NOT NULL,
                    is_valid INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (referrer_id) REFERENCES users (user_id),
                    FOREIGN KEY (referred_id) REFERENCES users (user_id),
                    UNIQUE(referrer_id, referred_id)
                )
            ''')
            
            # Таблица транзакций скинов
            await db.execute('''
                CREATE TABLE IF NOT EXISTS skin_transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    item_name TEXT NOT NULL,
                    price_rub INTEGER NOT NULL,
                    trade_id TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
            
            await db.commit()
    
    async def add_user(self, user_id: int, username: Optional[str], first_name: str, referrer_id: Optional[int] = None):
        """Добавить нового пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            try:
                await db.execute(
                    'INSERT INTO users (user_id, username, first_name, referrer_id) VALUES (?, ?, ?, ?)',
                    (user_id, username, first_name, referrer_id)
                )
                await db.commit()
                return True
            except aiosqlite.IntegrityError:
                return False
    
    async def get_user(self, user_id: int):
        """Получить пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute('SELECT * FROM users WHERE user_id = ?', (user_id,)) as cursor:
                return await cursor.fetchone()
    
    async def update_trade_url(self, user_id: int, trade_url: str):
        """Обновить трейд ссылку пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                'UPDATE users SET trade_url = ? WHERE user_id = ?',
                (trade_url, user_id)
            )
            await db.commit()
    
    async def add_referral(self, referrer_id: int, referred_id: int):
        """Добавить реферала"""
        async with aiosqlite.connect(self.db_path) as db:
            try:
                await db.execute(
                    'INSERT INTO referrals (referrer_id, referred_id) VALUES (?, ?)',
                    (referrer_id, referred_id)
                )
                # Увеличить счетчик рефералов
                await db.execute(
                    'UPDATE users SET referral_count = referral_count + 1 WHERE user_id = ?',
                    (referrer_id,)
                )
                await db.commit()
                return True
            except aiosqlite.IntegrityError:
                return False
    
    async def get_referral_count(self, user_id: int) -> int:
        """Получить количество рефералов"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                'SELECT COUNT(*) FROM referrals WHERE referrer_id = ? AND is_valid = 1',
                (user_id,)
            ) as cursor:
                result = await cursor.fetchone()
                return result[0] if result else 0
    
    async def mark_skin_received(self, user_id: int):
        """Отметить что пользователь получил скин"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                'UPDATE users SET skin_received = 1 WHERE user_id = ?',
                (user_id,)
            )
            await db.commit()
    
    async def add_skin_transaction(self, user_id: int, item_name: str, price_rub: int, trade_id: Optional[str] = None):
        """Добавить транзакцию скина"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                'INSERT INTO skin_transactions (user_id, item_name, price_rub, trade_id) VALUES (?, ?, ?, ?)',
                (user_id, item_name, price_rub, trade_id)
            )
            await db.commit()
    
    async def get_stats(self):
        """Получить статистику бота"""
        async with aiosqlite.connect(self.db_path) as db:
            # Всего пользователей
            async with db.execute('SELECT COUNT(*) FROM users') as cursor:
                total_users = (await cursor.fetchone())[0]
            
            # Получили скины
            async with db.execute('SELECT COUNT(*) FROM users WHERE skin_received = 1') as cursor:
                skins_given = (await cursor.fetchone())[0]
            
            # Всего рефералов
            async with db.execute('SELECT COUNT(*) FROM referrals WHERE is_valid = 1') as cursor:
                total_referrals = (await cursor.fetchone())[0]
            
            return {
                'total_users': total_users,
                'skins_given': skins_given,
                'total_referrals': total_referrals
            }
