#!/usr/bin/env python3
"""
Скрипт для автоматического постинга новостей (используется в cron)
"""
import asyncio
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from aiogram import Bot
from aiogram.enums import ParseMode
from bot.news_poster import NewsPoster
from config.settings import BOT_TOKEN, CHANNEL_ID
from database.db import Database

async def post_news():
    """Запостить новость"""
    bot = Bot(token=BOT_TOKEN)
    news_poster = NewsPoster()
    db = Database()
    
    max_attempts = 20  # Увеличил попытки
    posted = False
    
    for attempt in range(max_attempts):
        print(f"🔍 Попытка {attempt + 1}/{max_attempts}: Получаю новость...")
        
        news = await news_poster.get_random_news()
        
        # ТОЛЬКО CS2 НОВОСТИ!
        if not news.get('is_cs2'):
            print(f"❌ Не CS2: {news['title'][:60]}")
            continue
        
        # Проверяем что не повтор
        is_posted = await db.is_news_posted(news.get('link', news.get('url', '')))
        if is_posted:
            print(f"⚠️  Новость уже была, ищу другую")
            continue
        
        print(f"✅ CS2 новость: {news['title'][:80]}")
        
        # Только с картинкой
        if not news.get('image'):
            print(f"❌ Нет картинки, ищу другую")
            continue
        
        print(f"📸 Картинка: Есть")
        
        message = await news_poster.format_news_message(news)
        
        # Проверяем длину
        if len(message) > 1000:
            print(f"⚠️  Текст слишком длинный ({len(message)} символов), обрезаю...")
            # Убираем все HTML теги перед обрезкой
            import re
            message_clean = re.sub(r'<[^>]+>', '', message)
            if len(message_clean) > 950:
                message = message_clean[:950] + '...'
            else:
                message = message_clean
        
        try:
            print(f"📤 Постинг в канал...")
            await bot.send_photo(
                chat_id=CHANNEL_ID,
                photo=news['image'],
                caption=message,
                parse_mode=ParseMode.HTML
            )
            # Отмечаем что запостили
            await db.mark_news_posted(news.get('link', news.get('url', '')), news['title'])
            print(f"✅ Пост опубликован!")
            posted = True
            break
        except Exception as e:
            print(f"❌ Ошибка постинга: {e}")
            continue
    
    if not posted:
        print(f"❌ Нет CS2 новостей с картинками после {max_attempts} попыток")
    
    await bot.session.close()

if __name__ == '__main__':
    asyncio.run(post_news())
