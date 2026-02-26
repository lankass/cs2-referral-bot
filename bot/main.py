import logging
import asyncio
import sys
import os
import signal
import psutil
from datetime import datetime

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from apscheduler.schedulers.asyncio import AsyncIOScheduler

# Добавляем корневую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Импорты из нашего проекта
from config.settings import BOT_TOKEN, CHANNEL_ID, NEWS_POST_INTERVAL_MINUTES
from database.db import Database
from bot.handlers import router
from bot.channel_handlers import channel_router
from bot.news_poster import NewsPoster
from bot.middleware import SubscriptionMiddleware
from bot import admin_panel

# Настройка логирования
log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, 'bot.log')

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Глобальные объекты
db = Database()
news_poster = NewsPoster()

# Счетчик постов (минимум 20 новостей перед промо)
news_counter = 0
MIN_NEWS_BEFORE_PROMO = 20

async def post_news_job(bot: Bot):
    """Периодический постинг новостей"""
    global news_counter
    
    try:
        from datetime import datetime, timedelta
        
        # Получаем время последнего промо из базы данных
        last_promo_time = await db.get_last_promo_time()
        
        # СТРОГАЯ проверка: промо ТОЛЬКО если прошло 24 часа И набрано 20 новостей
        can_post_promo = False
        
        if news_counter >= MIN_NEWS_BEFORE_PROMO:
            if last_promo_time is None:
                # Первый запуск - разрешаем промо
                can_post_promo = True
                logger.info("Первый запуск - промо разрешено")
            else:
                # Проверяем что прошло минимум 24 часа
                time_since_promo = datetime.now() - last_promo_time
                if time_since_promo > timedelta(hours=24):
                    can_post_promo = True
                    logger.info(f"Прошло {time_since_promo.total_seconds() / 3600:.1f} часов с последнего промо - разрешено")
                else:
                    # Если не прошло 24 часа - логируем и НЕ постим промо
                    hours_left = 24 - (time_since_promo.total_seconds() / 3600)
                    logger.warning(f"⛔ ПРОМО ЗАБЛОКИРОВАНО: осталось {hours_left:.1f} часов до следующего промо (счетчик: {news_counter})")
        else:
            logger.info(f"Счетчик новостей: {news_counter}/{MIN_NEWS_BEFORE_PROMO}")
        
        if can_post_promo:
            # Постим промо
            message = await news_poster.create_promo_post()
            await bot.send_message(
                chat_id=CHANNEL_ID,
                text=message,
                parse_mode=ParseMode.HTML
            )
            
            # Сохраняем время промо в базу данных
            promo_time = datetime.now()
            await db.set_last_promo_time(promo_time)
            
            logger.info(f"✅ ПРОМО-ПОСТ ОПУБЛИКОВАН (после {news_counter} новостей, время: {promo_time})")
            
            # Сбрасываем счетчик
            news_counter = 0
        else:
            # Постим новость
            max_attempts = 10
            posted = False
            
            for attempt in range(max_attempts):
                news = await news_poster.get_random_news()
                
                # Если новостей вообще нет - пропускаем этот цикл постинга
                if not news:
                    logger.warning(f"Нет доступных новостей (попытка {attempt + 1})")
                    if attempt == max_attempts - 1:
                        logger.error("❌ Не удалось найти новости после всех попыток, пропускаю постинг")
                        # НЕ увеличиваем счетчик, чтобы не накапливались промо
                        return
                    continue
                
                # Проверяем что не повтор (по ссылке и заголовку)
                is_posted = await db.is_news_posted(news['link'], news.get('title'))
                if is_posted:
                    logger.info(f"Новость уже была, ищу другую (попытка {attempt + 1})")
                    continue
                
                # Только с картинкой
                if not news.get('image'):
                    logger.info(f"Новость без картинки, пропускаю (попытка {attempt + 1})")
                    continue
                
                message = await news_poster.format_news_message(news)
                
                try:
                    await bot.send_photo(
                        chat_id=CHANNEL_ID,
                        photo=news['image'],
                        caption=message,
                        parse_mode=ParseMode.HTML
                    )
                    # Отмечаем что запостили
                    await db.mark_news_posted(news['link'], news['title'])
                    
                    # Увеличиваем счетчик
                    news_counter += 1
                    
                    logger.info(f"✅ Новость опубликована: {news['title'][:50]}... (счетчик: {news_counter}/{MIN_NEWS_BEFORE_PROMO})")
                    posted = True
                    break
                except Exception as e:
                    logger.warning(f"Битая картинка, ищу другую (попытка {attempt + 1}): {e}")
                    continue
            
            if not posted:
                logger.error(f"❌ Не удалось найти новость с рабочей картинкой после {max_attempts} попыток")
                # НЕ увеличиваем счетчик, чтобы промо не постилось подряд
                
    except Exception as e:
        logger.error(f"❌ ОШИБКА при постинге новостей: {e}")

async def on_startup(bot: Bot):
    """Действия при запуске бота"""
    logger.info("Инициализация базы данных...")
    await db.init_db()
    logger.info("База данных инициализирована")
    
    # Очищаем старые записи о новостях
    await db.cleanup_old_news()
    logger.info("Старые записи о новостях очищены")

async def on_shutdown(bot: Bot):
    """Действия при остановке бота"""
    logger.info("Бот останавливается...")


def kill_existing_bots():
    """Убить все запущенные экземпляры бота"""
    current_pid = os.getpid()
    killed = 0
    
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            # Проверяем что это Python процесс с bot/main.py
            if proc.info['cmdline'] and 'python' in proc.info['name'].lower():
                cmdline = ' '.join(proc.info['cmdline'])
                if 'bot/main.py' in cmdline and proc.info['pid'] != current_pid:
                    logger.warning(f"Найден запущенный бот (PID: {proc.info['pid']}), убиваю...")
                    proc.kill()
                    killed += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    
    if killed > 0:
        logger.info(f"Убито старых процессов: {killed}")
        # Ждем немного чтобы процессы точно завершились
        import time
        time.sleep(2)
    
    return killed


async def main():
    """Главная функция"""
    # Убиваем старые экземпляры бота
    kill_existing_bots()
    
    logger.info("Запуск бота...")
    
    # Создаем бота с настройками по умолчанию
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    # Создаем диспетчер
    dp = Dispatcher()
    
    # Регистрируем middleware для проверки подписки
    dp.message.middleware(SubscriptionMiddleware())
    dp.callback_query.middleware(SubscriptionMiddleware())
    
    # Регистрируем роутеры с обработчиками (ВАЖНО: admin_panel первым!)
    dp.include_router(admin_panel.router)
    dp.include_router(router)
    dp.include_router(channel_router)  # Роутер для копирования из каналов
    
    # Регистрируем startup и shutdown хуки
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    
    # Настраиваем планировщик задач
    scheduler = AsyncIOScheduler()
    
    # Добавляем задачу постинга новостей (каждые 53 минуты)
    scheduler.add_job(
        post_news_job,
        'interval',
        minutes=NEWS_POST_INTERVAL_MINUTES,
        args=[bot],
        id='post_news',
        replace_existing=True
    )
    
    scheduler.start()
    logger.info(f"Автопостинг новостей настроен (каждые {NEWS_POST_INTERVAL_MINUTES} минут)")
    
    logger.info("ТОЧКА 1: Перед установкой команд")
    
    # Устанавливаем команды бота (меню) ДО start_polling
    logger.info("ТОЧКА 2: Устанавливаю команды бота в меню...")
    from aiogram.types import BotCommand
    try:
        logger.info("ТОЧКА 3: Внутри try")
        await bot.set_my_commands([
            BotCommand(command="start", description="🚀 Запустить бота"),
            BotCommand(command="profile", description="📊 Мой профиль"),
            BotCommand(command="referral", description="🔗 Реферальная ссылка"),
            BotCommand(command="tradeurl", description="🔗 Указать Trade URL"),
            BotCommand(command="claim", description="🎁 Получить скин"),
            BotCommand(command="help", description="❓ Помощь"),
        ])
        logger.info("✅ ТОЧКА 4: Команды бота установлены в меню!")
    except Exception as e:
        logger.error(f"❌ ТОЧКА 5: Ошибка установки команд: {e}")
    
    logger.info("ТОЧКА 6: После установки команд")
    logger.info("Бот успешно запущен и готов к работе!")
    
    try:
        # Запускаем polling
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        # Останавливаем планировщик
        scheduler.shutdown()
        await bot.session.close()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")

