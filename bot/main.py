import logging
import asyncio
import sys
import os
from datetime import datetime
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    ChatMemberHandler,
    ChatJoinRequestHandler
)
from telegram.constants import ParseMode

# Добавляем корневую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Импорты из нашего проекта
from config.settings import BOT_TOKEN, CHANNEL_ID, NEWS_POST_INTERVAL_HOURS
from database.db import Database
from bot.handlers import (
    start,
    profile,
    referral,
    help_command,
    set_trade_url,
    set_trade_url_button,
    claim_skin,
    claim_skin_button,
    back_button,
    register_referral,
    handle_chat_member,
    handle_chat_join_request,
    test_api_command
)
from bot.news_poster import NewsPoster

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Глобальные объекты
db = Database()
news_poster = NewsPoster()

async def post_news_job(context: ContextTypes.DEFAULT_TYPE):
    """Периодический постинг новостей"""
    try:
        # Чередуем новости и промо (50/50)
        import random
        if random.random() < 0.5:  # 50% шанс промо-поста
            message = await news_poster.create_promo_post()
            # Промо без картинки
            await context.bot.send_message(
                chat_id=CHANNEL_ID,
                text=message,
                parse_mode=ParseMode.HTML
            )
        else:
            news = await news_poster.get_random_news()
            message = news_poster.format_news_message(news)
            
            # Если есть картинка - отправляем с фото
            if news.get('image'):
                try:
                    await context.bot.send_photo(
                        chat_id=CHANNEL_ID,
                        photo=news['image'],
                        caption=message,
                        parse_mode=ParseMode.HTML
                    )
                except Exception as e:
                    logger.error(f"Ошибка отправки фото: {e}")
                    # Если не получилось с фото - отправляем текстом
                    await context.bot.send_message(
                        chat_id=CHANNEL_ID,
                        text=message,
                        parse_mode=ParseMode.HTML,
                        disable_web_page_preview=False
                    )
            else:
                # Без картинки
                await context.bot.send_message(
                    chat_id=CHANNEL_ID,
                    text=message,
                    parse_mode=ParseMode.HTML,
                    disable_web_page_preview=False
                )
        
        logger.info("Новость успешно опубликована")
    except Exception as e:
        logger.error(f"Ошибка при публикации новости: {e}")

async def post_startup_message(application: Application):
    """Отправить сообщение при запуске бота"""
    try:
        await application.bot.send_message(
            chat_id=CHANNEL_ID,
            text=(
                "🤖 <b>Бот запущен!</b>\n\n"
                "🎁 Получай бесплатные скины CS2!\n"
                "👉 @LankaSkins_bot"
            ),
            parse_mode=ParseMode.HTML
        )
        logger.info("Стартовое сообщение отправлено в канал")
    except Exception as e:
        logger.error(f"Ошибка отправки стартового сообщения: {e}")

async def initialize_bot(application: Application):
    """Инициализация бота"""
    logger.info("Инициализация базы данных...")
    await db.init_db()
    logger.info("База данных инициализирована")
    
    # Отправляем сообщение о запуске
    await post_startup_message(application)
    
    # Запускаем периодический постинг новостей
    job_queue = application.job_queue
    job_queue.run_repeating(
        post_news_job,
        interval=NEWS_POST_INTERVAL_HOURS * 3600,  # Конвертируем часы в секунды
        first=60  # Первый пост через 60 секунд после запуска
    )
    logger.info(f"Автопостинг новостей настроен (каждый {NEWS_POST_INTERVAL_HOURS} час)")

def main():
    """Запуск бота"""
    logger.info("Запуск бота...")
    
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("profile", profile))
    application.add_handler(CommandHandler("referral", referral))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("tradeurl", set_trade_url))
    application.add_handler(CommandHandler("claim", claim_skin))
    application.add_handler(CommandHandler("ref", register_referral))
    application.add_handler(CommandHandler("testapi", test_api_command))
    
    # Обработчик всех сообщений (для отладки)
    from telegram.ext import MessageHandler, filters
    async def debug_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.message and update.message.forward_from_chat:
            logger.info(f"Переслано из: ID={update.message.forward_from_chat.id}, Title={update.message.forward_from_chat.title}")
            await update.message.reply_text(
                f"ID канала: <code>{update.message.forward_from_chat.id}</code>",
                parse_mode=ParseMode.HTML
            )
    application.add_handler(MessageHandler(filters.FORWARDED, debug_message))
    
    # Обработчик новых участников канала
    application.add_handler(ChatMemberHandler(handle_chat_member, ChatMemberHandler.CHAT_MEMBER))
    
    # Обработчик запросов на вступление
    application.add_handler(ChatJoinRequestHandler(handle_chat_join_request))
    
    # Регистрируем обработчики кнопок
    application.add_handler(CallbackQueryHandler(profile, pattern='^profile$'))
    application.add_handler(CallbackQueryHandler(referral, pattern='^referral$'))
    application.add_handler(CallbackQueryHandler(help_command, pattern='^help$'))
    application.add_handler(CallbackQueryHandler(set_trade_url_button, pattern='^set_tradeurl$'))
    application.add_handler(CallbackQueryHandler(claim_skin_button, pattern='^claim$'))
    application.add_handler(CallbackQueryHandler(back_button, pattern='^back$'))
    
    # Инициализация при запуске
    application.post_init = initialize_bot
    
    # Запускаем бота
    logger.info("Бот успешно запущен и готов к работе!")
    application.run_polling(allowed_updates=[
        Update.MESSAGE, 
        Update.CALLBACK_QUERY, 
        Update.CHAT_MEMBER,
        Update.CHAT_JOIN_REQUEST
    ])

if __name__ == '__main__':
    main()
