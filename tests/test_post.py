import asyncio
import sys
import os

# Добавляем корневую директорию в путь
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from bot.news_poster import NewsPoster
from aiogram import Bot
from aiogram.enums import ParseMode

async def test_post():
    bot = Bot(token='8592101404:AAGgqR2p1Ml8eYIwzJENzYaoCOUt1KYdbNg')
    news_poster = NewsPoster()
    
    # Получаем случайную новость
    news = await news_poster.get_random_news()
    message = news_poster.format_news_message(news)
    
    print(f"Новость: {news['title']}\n")
    print(f"Текст:\n{message}\n")
    
    # Отправляем в канал
    await bot.send_message(
        chat_id='-1003739646266',
        text=message,
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=False
    )
    print('✅ Новость опубликована!')
    
    await bot.session.close()

asyncio.run(test_post())
