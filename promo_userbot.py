#!/usr/bin/env python3
"""
Юзербот для автоматического продвижения канала в Telegram группах
"""
import asyncio
import random
from telethon import TelegramClient
from telethon.errors import FloodWaitError, ChatWriteForbiddenError, UserDeactivatedBanError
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

# Сообщение для рассылки (ТОЛЬКО ВТОРОЙ ВАРИАНТ)
PROMO_MESSAGE = (
    f"💎 Халява для CS2 игроков!\n\n"
    f"Зови 5 друзей → получаешь скин\n"
    f"Все автоматом, без обмана ✅\n\n"
    f"Бот: {BOT_USERNAME}\n"
    f"Новости CS2: {CHANNEL_USERNAME}"
)

# Список групп для рекламы CS:GO/CS2
# ВАЖНО: Сначала вступи в эти группы через Telegram!
TARGET_GROUPS = [
    # Популярные открытые чаты (проверь что они существуют)
    # Формат: '@username' или ID группы
    
    # Пример (ЗАМЕНИ НА РЕАЛЬНЫЕ):
    # '@csgo_ru',
    # '@cs2_chat',
    # '@gaming_ru',
    
    # ===== ДОБАВЬ СЮДА СВОИ ГРУППЫ =====
    # 1. Открой Telegram
    # 2. Найди группу через поиск
    # 3. Вступи в неё
    # 4. Скопируй @username
    # 5. Добавь сюда
    
]

# Проверка что список не пустой
if not TARGET_GROUPS:
    import logging
    logging.warning("""
    ⚠️ TARGET_GROUPS пуст! 
    
    Как добавить группы:
    1. Открой Telegram
    2. Поиск: "CS2 чат", "CSGO обсуждение"
    3. Вступи в группы
    4. Добавь их @username в TARGET_GROUPS
    5. Загрузи файл на сервер
    """)

# Настройки безопасности
MIN_DELAY = 300  # Минимум 5 минут между сообщениями
MAX_DELAY = 900  # Максимум 15 минут
MESSAGES_PER_DAY = 20  # Максимум сообщений в день


class PromoUserbot:
    def __init__(self):
        # Используем файл сессии
        self.client = TelegramClient(SESSION_FILE, API_ID, API_HASH)
        self.messages_sent_today = 0
        self.last_reset = datetime.now()
        self.is_running = True
        self.stats_file = 'userbot_stats.txt'
        self.load_stats()
    
    def load_stats(self):
        """Загрузить статистику из файла"""
        try:
            if os.path.exists(self.stats_file):
                with open(self.stats_file, 'r') as f:
                    data = f.read().strip().split('\n')
                    if len(data) >= 2:
                        self.messages_sent_today = int(data[0])
                        self.last_reset = datetime.fromisoformat(data[1])
                        
                        # Сброс если новый день
                        if datetime.now().date() > self.last_reset.date():
                            self.messages_sent_today = 0
                            self.last_reset = datetime.now()
                            self.save_stats()
        except Exception as e:
            logger.error(f"Ошибка загрузки статистики: {e}")
    
    def save_stats(self):
        """Сохранить статистику в файл"""
        try:
            with open(self.stats_file, 'w') as f:
                f.write(f"{self.messages_sent_today}\n")
                f.write(f"{self.last_reset.isoformat()}\n")
        except Exception as e:
            logger.error(f"Ошибка сохранения статистики: {e}")
    
    async def start(self):
        """Запуск юзербота"""
        try:
            # Подключаемся
            await self.client.connect()
            
            # Проверяем авторизацию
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
            
            # Запускаем рассылку
            await self.run_promo()
            
        except UserDeactivatedBanError:
            logger.error("❌ АККАУНТ ЗАБАНЕН! Используй другой аккаунт")
            self.is_running = False
        except Exception as e:
            logger.error(f"❌ Ошибка запуска: {e}")
            raise
    
    async def run_promo(self):
        """Основной цикл рассылки"""
        while self.is_running:
            try:
                # Сброс счетчика в новый день
                if datetime.now().date() > self.last_reset.date():
                    self.messages_sent_today = 0
                    self.last_reset = datetime.now()
                    self.save_stats()  # Сохраняем сброс
                    logger.info("🔄 Счетчик сообщений сброшен")
                
                # Проверка лимита
                if self.messages_sent_today >= MESSAGES_PER_DAY:
                    logger.info(f"⏸ Достигнут дневной лимит ({MESSAGES_PER_DAY} сообщений)")
                    logger.info(f"💤 Спим до следующего дня...")
                    await asyncio.sleep(3600)  # Ждем час
                    continue
                
                # Отправляем сообщение в случайную группу
                if TARGET_GROUPS:
                    await self.send_promo_message()
                else:
                    logger.warning("⚠️ Список групп пуст! Добавь группы в TARGET_GROUPS")
                    logger.info("📝 Редактируй файл promo_userbot.py и добавь группы")
                    await asyncio.sleep(300)  # Ждем 5 минут
                    continue
                
                # Случайная задержка
                delay = random.randint(MIN_DELAY, MAX_DELAY)
                logger.info(f"⏳ Следующее сообщение через {delay // 60} минут")
                await asyncio.sleep(delay)
                
            except KeyboardInterrupt:
                logger.info("⏹ Остановка по Ctrl+C")
                self.is_running = False
                break
            except Exception as e:
                logger.error(f"❌ Ошибка в цикле: {e}")
                await asyncio.sleep(60)
    
    async def send_promo_message(self):
        """Отправить промо сообщение"""
        try:
            # Выбираем случайную группу
            group = random.choice(TARGET_GROUPS)
            
            logger.info(f"📤 Отправляю сообщение в {group}...")
            
            # Отправляем
            await self.client.send_message(group, PROMO_MESSAGE)
            
            self.messages_sent_today += 1
            self.save_stats()  # Сохраняем статистику
            logger.info(f"✅ Сообщение отправлено! ({self.messages_sent_today}/{MESSAGES_PER_DAY})")
            
        except FloodWaitError as e:
            wait_time = e.seconds
            logger.warning(f"⚠️ FloodWait: Telegram просит подождать {wait_time} секунд ({wait_time // 60} минут)")
            logger.info(f"💤 Засыпаю на {wait_time} секунд...")
            await asyncio.sleep(wait_time)
        
        except ChatWriteForbiddenError:
            logger.error(f"❌ Нет прав писать в {group} (возможно не участник или бан)")
            logger.info(f"🗑 Удаляю {group} из списка")
            if group in TARGET_GROUPS:
                TARGET_GROUPS.remove(group)
        
        except ValueError as e:
            logger.error(f"❌ Неверный формат группы {group}: {e}")
            if group in TARGET_GROUPS:
                TARGET_GROUPS.remove(group)
        
        except Exception as e:
            logger.error(f"❌ Ошибка отправки в {group}: {e}")
            logger.info(f"⏭ Пропускаю эту группу и продолжаю...")
    
    async def stop(self):
        """Остановка юзербота"""
        await self.client.disconnect()
        logger.info("🛑 Юзербот остановлен")


async def main():
    """Главная функция"""
    bot = PromoUserbot()
    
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
║          ЮЗЕРБОТ ДЛЯ ПРОДВИЖЕНИЯ КАНАЛА                 ║
╚══════════════════════════════════════════════════════════╝

⚙️  НАСТРОЙКИ:
- Сообщений в день: {MESSAGES_PER_DAY}
- Задержка: {MIN_DELAY // 60}-{MAX_DELAY // 60} минут
- Групп в списке: {len(TARGET_GROUPS)}
- Канал: {CHANNEL_USERNAME}
- Бот: {BOT_USERNAME}

🚀 Запуск юзербота...
""")
    
    asyncio.run(main())
