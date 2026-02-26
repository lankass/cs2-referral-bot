#!/usr/bin/env python3
"""
Юзербот для рассылки в личные сообщения участникам CS2/CSGO чатов
"""
import asyncio
import random
from telethon import TelegramClient
from telethon.errors import (
    FloodWaitError, 
    UserPrivacyRestrictedError, 
    UserIsBlockedError,
    ChatWriteForbiddenError,
    PeerFloodError,
    UserDeactivatedBanError
)
from telethon.tl.functions.channels import GetParticipantsRequest
from telethon.tl.types import ChannelParticipantsRecent
import logging
from datetime import datetime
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
SESSION_FILE = 'userbot_session'

# Настройки промо
CHANNEL_USERNAME = '@LankaCS2'
BOT_USERNAME = '@LankaSkins_bot'

# Сообщение для рассылки
PROMO_MESSAGE = (
    f"💎 Халява для CS2 игроков!\n\n"
    f"Зови 5 друзей → получаешь скин\n"
    f"Все автоматом, без обмана ✅\n\n"
    f"Бот: {BOT_USERNAME}\n"
    f"Новости CS2: {CHANNEL_USERNAME}"
)

# Чаты откуда брать участников
SOURCE_CHATS = [
    '@csgo4at',  # Чат CS2 NEWS (19k участников)
]

# Настройки безопасности для личных сообщений
MIN_DELAY = 60   # Минимум 1 минута между сообщениями
MAX_DELAY = 180  # Максимум 3 минуты
MESSAGES_PER_DAY = 50  # Максимум 50 сообщений в день (для ЛС строже лимиты!)
MAX_PARTICIPANTS = 200  # Максимум участников для парсинга за раз


class DMPromoUserbot:
    def __init__(self):
        self.client = TelegramClient(SESSION_FILE, API_ID, API_HASH)
        self.messages_sent_today = 0
        self.last_reset = datetime.now()
        self.is_running = True
        self.stats_file = 'dm_userbot_stats.txt'
        self.sent_users_file = 'sent_users.txt'
        self.sent_users = set()
        self.load_stats()
        self.load_sent_users()
    
    def load_stats(self):
        """Загрузить статистику"""
        try:
            if os.path.exists(self.stats_file):
                with open(self.stats_file, 'r') as f:
                    data = f.read().strip().split('\n')
                    if len(data) >= 2:
                        self.messages_sent_today = int(data[0])
                        self.last_reset = datetime.fromisoformat(data[1])
                        
                        if datetime.now().date() > self.last_reset.date():
                            self.messages_sent_today = 0
                            self.last_reset = datetime.now()
                            self.save_stats()
        except Exception as e:
            logger.error(f"Ошибка загрузки статистики: {e}")
    
    def save_stats(self):
        """Сохранить статистику"""
        try:
            with open(self.stats_file, 'w') as f:
                f.write(f"{self.messages_sent_today}\n")
                f.write(f"{self.last_reset.isoformat()}\n")
        except Exception as e:
            logger.error(f"Ошибка сохранения статистики: {e}")
    
    def load_sent_users(self):
        """Загрузить список пользователей которым уже отправили"""
        try:
            if os.path.exists(self.sent_users_file):
                with open(self.sent_users_file, 'r') as f:
                    self.sent_users = set(int(line.strip()) for line in f if line.strip())
                logger.info(f"Загружено {len(self.sent_users)} пользователей из истории")
        except Exception as e:
            logger.error(f"Ошибка загрузки истории: {e}")
    
    def save_sent_user(self, user_id):
        """Сохранить ID пользователя которому отправили"""
        try:
            self.sent_users.add(user_id)
            with open(self.sent_users_file, 'a') as f:
                f.write(f"{user_id}\n")
        except Exception as e:
            logger.error(f"Ошибка сохранения ID: {e}")
    
    async def get_chat_participants(self, chat):
        """Получить участников чата"""
        try:
            logger.info(f"📥 Получаю участников из {chat}...")
            
            # Получаем чат
            chat_entity = await self.client.get_entity(chat)
            
            # Получаем участников
            participants = await self.client(GetParticipantsRequest(
                channel=chat_entity,
                filter=ChannelParticipantsRecent(),
                offset=0,
                limit=MAX_PARTICIPANTS,
                hash=0
            ))
            
            # Фильтруем: только реальные пользователи, не боты, не удалённые
            users = []
            for user in participants.users:
                # Пропускаем ботов
                if user.bot:
                    continue
                
                # Пропускаем удалённые аккаунты
                if user.deleted:
                    continue
                
                # Пропускаем тех кому уже отправили
                if user.id in self.sent_users:
                    continue
                
                # Пропускаем себя
                me = await self.client.get_me()
                if user.id == me.id:
                    continue
                
                users.append(user)
            
            logger.info(f"✅ Найдено {len(users)} новых участников (всего было {len(participants.users)})")
            return users
            
        except Exception as e:
            logger.error(f"❌ Ошибка получения участников из {chat}: {e}")
            return []
    
    async def send_dm(self, user):
        """Отправить личное сообщение пользователю"""
        try:
            # Отправляем
            await self.client.send_message(user, PROMO_MESSAGE)
            
            self.messages_sent_today += 1
            self.save_stats()
            self.save_sent_user(user.id)
            
            username = f"@{user.username}" if user.username else "без username"
            logger.info(f"✅ Отправлено: {user.first_name} ({username}) | {self.messages_sent_today}/{MESSAGES_PER_DAY}")
            
            return True
            
        except UserPrivacyRestrictedError:
            logger.warning(f"⚠️ {user.first_name} - закрытые ЛС")
            self.save_sent_user(user.id)  # Сохраняем чтобы не пытаться снова
            return False
            
        except UserIsBlockedError:
            logger.warning(f"⚠️ {user.first_name} - заблокировал бота")
            self.save_sent_user(user.id)
            return False
            
        except PeerFloodError:
            logger.error("❌ PEER FLOOD! Telegram ограничил отправку. Нужно подождать 24 часа")
            logger.info("💤 Останавливаю рассылку на сутки...")
            await asyncio.sleep(86400)  # 24 часа
            return False
            
        except FloodWaitError as e:
            wait_time = e.seconds
            logger.warning(f"⚠️ FloodWait: ждём {wait_time} секунд ({wait_time // 60} минут)")
            await asyncio.sleep(wait_time)
            return False
            
        except Exception as e:
            logger.error(f"❌ Ошибка отправки {user.first_name}: {e}")
            return False
    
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
            
            # Запускаем рассылку
            await self.run_dm_promo()
            
        except UserDeactivatedBanError:
            logger.error("❌ АККАУНТ ЗАБАНЕН!")
            self.is_running = False
        except Exception as e:
            logger.error(f"❌ Ошибка запуска: {e}")
            raise
    
    async def run_dm_promo(self):
        """Основной цикл рассылки в ЛС"""
        while self.is_running:
            try:
                # Сброс счетчика в новый день
                if datetime.now().date() > self.last_reset.date():
                    self.messages_sent_today = 0
                    self.last_reset = datetime.now()
                    self.save_stats()
                    logger.info("🔄 Счетчик сообщений сброшен")
                
                # Проверка лимита
                if self.messages_sent_today >= MESSAGES_PER_DAY:
                    logger.info(f"⏸ Достигнут дневной лимит ({MESSAGES_PER_DAY} сообщений)")
                    logger.info(f"💤 Спим до следующего дня...")
                    await asyncio.sleep(3600)
                    continue
                
                # Получаем участников из чатов
                all_users = []
                for chat in SOURCE_CHATS:
                    users = await self.get_chat_participants(chat)
                    all_users.extend(users)
                    await asyncio.sleep(5)  # Задержка между чатами
                
                if not all_users:
                    logger.warning("⚠️ Нет новых пользователей для рассылки")
                    logger.info("💤 Спим 1 час...")
                    await asyncio.sleep(3600)
                    continue
                
                # Перемешиваем список
                random.shuffle(all_users)
                
                logger.info(f"📤 Начинаю рассылку для {len(all_users)} пользователей...")
                
                # Отправляем сообщения
                for user in all_users:
                    # Проверка лимита
                    if self.messages_sent_today >= MESSAGES_PER_DAY:
                        logger.info(f"⏸ Достигнут дневной лимит")
                        break
                    
                    # Отправляем
                    await self.send_dm(user)
                    
                    # Случайная задержка
                    delay = random.randint(MIN_DELAY, MAX_DELAY)
                    logger.info(f"⏳ Жду {delay} секунд...")
                    await asyncio.sleep(delay)
                
                # После обработки всех пользователей - ждём
                logger.info("✅ Обработаны все пользователи")
                logger.info("💤 Спим 6 часов перед следующим циклом...")
                await asyncio.sleep(21600)  # 6 часов
                
            except KeyboardInterrupt:
                logger.info("⏹ Остановка по Ctrl+C")
                self.is_running = False
                break
            except Exception as e:
                logger.error(f"❌ Ошибка в цикле: {e}")
                await asyncio.sleep(60)
    
    async def stop(self):
        """Остановка юзербота"""
        await self.client.disconnect()
        logger.info("🛑 Юзербот остановлен")


async def main():
    """Главная функция"""
    bot = DMPromoUserbot()
    
    try:
        await bot.start()
    except KeyboardInterrupt:
        logger.info("⏹ Остановка по Ctrl+C")
        await bot.stop()
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
        await bot.stop()


if __name__ == '__main__':
    print(f"""
╔══════════════════════════════════════════════════════════╗
║          РАССЫЛКА В ЛИЧНЫЕ СООБЩЕНИЯ                    ║
╚══════════════════════════════════════════════════════════╝

⚙️  НАСТРОЙКИ:
- Сообщений в день: {MESSAGES_PER_DAY}
- Задержка: {MIN_DELAY}-{MAX_DELAY} секунд
- Чатов-источников: {len(SOURCE_CHATS)}
- Канал: {CHANNEL_USERNAME}
- Бот: {BOT_USERNAME}

⚠️  ВАЖНО:
- Рассылка в ЛС - это рискованно!
- Telegram может ограничить аккаунт (PeerFlood)
- Используй старый аккаунт, не основной
- Не превышай лимиты

🚀 Запуск юзербота...
""")
    
    asyncio.run(main())
