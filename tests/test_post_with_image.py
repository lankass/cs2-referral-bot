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
    
    print(f"Новость: {news['title']}")
    print(f"Картинка: {news.get('image', 'Нет')}\n")
    print(f"Текст:\n{message}\n")
    
    # Отправляем в канал
    if news.get('image'):
        try:
            await bot.send_photo(
                chat_id='-1003739646266',
                photo=news['image'],
                caption=message,
                parse_mode=ParseMode.HTML
            )
            print('✅ Новость с картинкой опубликована!')
        except Exception as e:
            print(f'❌ Ошибка с картинкой: {e}')
            # Пробуем без картинки
            await bot.send_message(
                chat_id='-1003739646266',
                text=message,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=False
            )
            print('✅ Новость без картинки опубликована!')
    else:
        await bot.send_message(
            chat_id='-1003739646266',
            text=message,
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=False
        )
        print('✅ Новость без картинки опубликована!')
    
    await bot.session.close()

asyncio.run(test_post())
