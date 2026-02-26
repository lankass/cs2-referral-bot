import asyncio
import sys
import os

# Добавляем корневую директорию в путь
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from bot.news_poster import NewsPoster
from aiogram import Bot
from aiogram.enums import ParseMode

async def test_promo():
    bot = Bot(token='8592101404:AAGgqR2p1Ml8eYIwzJENzYaoCOUt1KYdbNg')
    news_poster = NewsPoster()
    
    # Получаем промо-пост
    message = await news_poster.create_promo_post()
    
    print(f"Отправляю промо:\n{message}\n")
    
    # Отправляем в канал
    await bot.send_message(
        chat_id='-1003739646266',
        text=message,
        parse_mode=ParseMode.HTML
    )
    print('✅ Промо опубликовано!')
    
    await bot.session.close()

asyncio.run(test_promo())
