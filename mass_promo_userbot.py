#!/usr/bin/env python3
"""
Массовая рассылка через юзербот в CS2 группы из found_groups.json
"""
import asyncio
import random
import json
from telethon import TelegramClient
from telethon.errors import FloodWaitError, ChatWriteForbiddenError, UserDeactivatedBanError, UserBannedInChannelError
import logging
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Настройки из .env
API_ID = int(os.getenv('USERBOT_API_ID', '32422733'))
API_HASH = os.getenv('USERBOT_API_HASH', '2bf5f1ca6e469c98e4f7d0df0470fe78')

# Файл сессии
SESSION_FILE = 'userbot_session'

# Настройки промо
CHANNEL_USERNAME = '@LankaCS2'
BOT_USERNAME = '@LankaSkins_bot'

# Варианты сообщений (случайный выбор для разнообразия)
PROMO_MESSAGES = [
    (
        f"💎 Халява для CS2 игроков!\n\n"
        f"Зови 5 друзей → получаешь скин\n"
        f"Все автоматом, без обмана ✅\n\n"
        f"Бот: {BOT_USERNAME}\n"
        f"Новости CS2: {CHANNEL_USERNAME}"
    ),
    (
        f"🎁 Бесплатные скины CS2!\n\n"
        f"5 рефералов = скин на твой аккаунт\n"
        f"Реально работает, проверено 💯\n\n"
        f"Жми: {BOT_USERNAME}\n"
        f"Канал: {CHANNEL_USERNAME}"
    ),
    (
        f"🔥 Раздача скинов CS2\n\n"
        f"Приглашаешь друзей → забираешь скин\n"
        f"Без вложений, всё честно ✅\n\n"
        f"{BOT_USERNAME}\n"
        f"{CHANNEL_USERNAME}"
    ),
]

# Настройки безопасности
MIN_DELAY = 120  # Минимум 2 минуты между сообщениями
MAX_DELAY = 180  # Максимум 3 минуты
MESSAGES_PER_SESSION = 30  # Максимум сообщений за сессию
PAUSE_AFTER_SESSION = 3600  # Пауза после сессии (1 час)

# Фильтры групп
MIN_MEMBERS = 50  # Минимум участников в группе
EXCLUDE_CATEGORIES = ['other']  # Исключить категории
PRIORITY_CATEGORIES = ['chat', 'trading', 'esports']  # Приоритетные категории


class MassPromoUserbot:
    def __init__(self):
        self.client = TelegramClient(SESSION_FILE, API_ID, API_HASH)
        self.messages_sent = 0
        self.successful_sends = 0
        self.successful_groups = []  # Список успешных групп
        self.failed_groups = []
        self.is_running = True
        self.stats_file = 'mass_promo_stats.json'
        self.groups = []
        self.load_groups()
        self.load_stats()
    
    def load_groups(self):
        """Загрузить группы из JSON"""
        try:
            with open('found_groups.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
                all_groups = data.get('groups', [])
                
                # Фильтруем группы
                self.groups = [
                    g for g in all_groups
                    if g.get('members', 0) >= MIN_MEMBERS
                    and g.get('category') not in EXCLUDE_CATEGORIES
                ]
                
                # Сортируем: сначала приоритетные категории, потом по количеству участников
                def sort_key(group):
                    category_priority = 0
                    if group.get('category') in PRIORITY_CATEGORIES:
                        category_priority = PRIORITY_CATEGORIES.index(group.get('category'))
                    else:
                        category_priority = 999
                    return (category_priority, -group.get('members', 0))
                
                self.groups.sort(key=sort_key)
                
                logger.info(f"✅ Загружено {len(self.groups)} групп из {len(all_groups)}")
                logger.info(f"📊 Фильтры: минимум {MIN_MEMBERS} участников, исключены: {EXCLUDE_CATEGORIES}")
                
        except FileNotFoundError:
            logger.error("❌ Файл found_groups.json не найден!")
            self.groups = []
        except Exception as e:
            logger.error(f"❌ Ошибка загрузки групп: {e}")
            self.groups = []
    
    def load_stats(self):
        """Загрузить статистику"""
        try:
            if os.path.exists(self.stats_file):
                with open(self.stats_file, 'r', encoding='utf-8') as f:
                    stats = json.load(f)
                    self.messages_sent = stats.get('messages_sent', 0)
                    self.successful_sends = stats.get('successful_sends', 0)
                    self.successful_groups = stats.get('successful_groups', [])
                    self.failed_groups = stats.get('failed_groups', [])
                    logger.info(f"📊 Загружена статистика: {self.successful_sends} успешных отправок")
        except Exception as e:
            logger.error(f"Ошибка загрузки статистики: {e}")
    
    def save_stats(self):
        """Сохранить статистику"""
        try:
            stats = {
                'messages_sent': self.messages_sent,
                'successful_sends': self.successful_sends,
                'successful_groups': self.successful_groups,
                'failed_groups': self.failed_groups,
                'last_update': datetime.now().isoformat()
            }
            with open(self.stats_file, 'w', encoding='utf-8') as f:
                json.dump(stats, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Ошибка сохранения статистики: {e}")
    
    async def start(self):
        """Запуск юзербота"""
        try:
            await self.client.connect()
            
            if not await self.client.is_user_authorized():
                logger.error("❌ Сессия не авторизована!")
                logger.info("📱 Запусти: python3 login_userbot.py")
                self.is_running = False
                return
            
            logger.info("✅ Юзербот запущен!")
            
            me = await self.client.get_me()
            logger.info(f"👤 Аккаунт: {me.first_name} (ID: {me.id})")
            if me.username:
                logger.info(f"   Username: @{me.username}")
            
            await self.run_mass_promo()
            
        except UserDeactivatedBanError:
            logger.error("❌ АККАУНТ ЗАБАНЕН! Используй другой аккаунт")
            self.is_running = False
        except Exception as e:
            logger.error(f"❌ Ошибка запуска: {e}")
            raise
    
    async def run_mass_promo(self):
        """Массовая рассылка"""
        if not self.groups:
            logger.error("❌ Нет групп для рассылки!")
            return
        
        logger.info(f"\n{'='*60}")
        logger.info(f"🚀 НАЧИНАЕМ МАССОВУЮ РАССЫЛКУ")
        logger.info(f"{'='*60}")
        logger.info(f"📊 Групп в очереди: {len(self.groups)}")
        logger.info(f"⚙️  Лимит за сессию: {MESSAGES_PER_SESSION}")
        logger.info(f"⏱  Задержка: {MIN_DELAY}-{MAX_DELAY} сек")
        logger.info(f"{'='*60}\n")
        
        session_count = 0
        
        for idx, group in enumerate(self.groups, 1):
            if not self.is_running:
                break
            
            # Проверка лимита сессии
            if session_count >= MESSAGES_PER_SESSION:
                logger.info(f"\n{'='*60}")
                logger.info(f"⏸  ДОСТИГНУТ ЛИМИТ СЕССИИ ({MESSAGES_PER_SESSION} сообщений)")
                logger.info(f"💤 Пауза {PAUSE_AFTER_SESSION // 60} минут...")
                logger.info(f"{'='*60}\n")
                await asyncio.sleep(PAUSE_AFTER_SESSION)
                session_count = 0
            
            # Пропускаем группы из failed_groups
            group_id = group.get('username') or group.get('id')
            if group_id in self.failed_groups:
                logger.info(f"⏭  [{idx}/{len(self.groups)}] Пропускаю {group_id} (ранее не удалось)")
                continue
            
            # Отправляем сообщение
            success = await self.send_to_group(group, idx, len(self.groups))
            
            if success:
                session_count += 1
                self.successful_sends += 1
                self.successful_groups.append(group_id)  # Добавляем в список успешных
            
            self.messages_sent += 1
            self.save_stats()
            
            # Задержка между сообщениями
            if idx < len(self.groups):
                delay = random.randint(MIN_DELAY, MAX_DELAY)
                logger.info(f"⏳ Пауза {delay} сек ({delay // 60} мин)...\n")
                await asyncio.sleep(delay)
        
        # Финальная статистика
        logger.info(f"\n{'='*60}")
        logger.info(f"🏁 РАССЫЛКА ЗАВЕРШЕНА")
        logger.info(f"{'='*60}")
        logger.info(f"✅ Успешно отправлено: {self.successful_sends}")
        logger.info(f"❌ Не удалось: {len(self.failed_groups)}")
        logger.info(f"📊 Всего попыток: {self.messages_sent}")
        logger.info(f"{'='*60}\n")
    
    async def send_to_group(self, group, current, total):
        """Отправить сообщение в группу"""
        group_id = group.get('username') or group.get('id')
        group_name = group.get('name', 'Unknown')
        members = group.get('members', 0)
        category = group.get('category', 'unknown')
        
        try:
            logger.info(f"📤 [{current}/{total}] {group_id}")
            logger.info(f"   📝 {group_name}")
            logger.info(f"   👥 {members:,} участников | 🏷 {category}")
            
            # Выбираем случайное сообщение
            message = random.choice(PROMO_MESSAGES)
            
            # Отправляем
            await self.client.send_message(group_id, message)
            
            logger.info(f"   ✅ ОТПРАВЛЕНО!")
            return True
            
        except FloodWaitError as e:
            wait_time = e.seconds
            logger.warning(f"   ⚠️  FloodWait: {wait_time} сек ({wait_time // 60} мин)")
            logger.info(f"   💤 Засыпаю...")
            await asyncio.sleep(wait_time + 10)
            return False
        
        except ChatWriteForbiddenError:
            logger.error(f"   ❌ Нет прав писать (не участник или бан)")
            self.failed_groups.append(group_id)
            return False
        
        except UserBannedInChannelError:
            logger.error(f"   ❌ Забанен в этой группе")
            self.failed_groups.append(group_id)
            return False
        
        except ValueError as e:
            logger.error(f"   ❌ Неверный формат: {e}")
            self.failed_groups.append(group_id)
            return False
        
        except Exception as e:
            logger.error(f"   ❌ Ошибка: {e}")
            self.failed_groups.append(group_id)
            return False
    
    async def stop(self):
        """Остановка"""
        self.save_stats()
        await self.client.disconnect()
        logger.info("🛑 Юзербот остановлен")


async def main():
    """Главная функция"""
    bot = MassPromoUserbot()
    
    try:
        await bot.start()
    except KeyboardInterrupt:
        logger.info("\n⏹ Остановка по Ctrl+C")
        await bot.stop()
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
        await bot.stop()


if __name__ == '__main__':
    print(f"""
╔══════════════════════════════════════════════════════════╗
║       МАССОВАЯ РАССЫЛКА В CS2 ГРУППЫ                    ║
╚══════════════════════════════════════════════════════════╝

⚙️  НАСТРОЙКИ:
- Сообщений за сессию: {MESSAGES_PER_SESSION}
- Задержка: {MIN_DELAY}-{MAX_DELAY} сек
- Пауза после сессии: {PAUSE_AFTER_SESSION // 60} мин
- Минимум участников: {MIN_MEMBERS}
- Канал: {CHANNEL_USERNAME}
- Бот: {BOT_USERNAME}

🚀 Запуск массовой рассылки...
""")
    
    asyncio.run(main())
