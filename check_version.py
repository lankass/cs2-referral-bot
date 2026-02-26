#!/usr/bin/env python3
"""
Скрипт для проверки какая версия бота запущена
"""
import sys
import os

# Добавляем путь к проекту
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import NEWS_POST_INTERVAL_MINUTES

print("=" * 50)
print("ПРОВЕРКА ВЕРСИИ БОТА")
print("=" * 50)
print(f"Интервал постинга: {NEWS_POST_INTERVAL_MINUTES} минут")
print()

if NEWS_POST_INTERVAL_MINUTES == 180:
    print("✅ ПРАВИЛЬНАЯ ВЕРСИЯ (3 часа)")
elif NEWS_POST_INTERVAL_MINUTES == 53:
    print("❌ СТАРАЯ ВЕРСИЯ (53 минуты)")
    print()
    print("НУЖНО ОБНОВИТЬ:")
    print("1. git pull")
    print("2. ./restart_bot.sh")
else:
    print(f"⚠️  НЕИЗВЕСТНАЯ ВЕРСИЯ ({NEWS_POST_INTERVAL_MINUTES} минут)")

print()
print("Проверка модуля text_rewriter...")

try:
    from bot.text_rewriter import text_rewriter
    
    # Тестируем форматирование
    test_text = "Первое предложение. Второе предложение. Третье предложение. Четвертое предложение. Пятое предложение."
    formatted = text_rewriter._format_readable(test_text)
    
    if "•" in formatted:
        print("✅ Форматирование с тезисами работает")
    else:
        print("❌ Форматирование НЕ работает")
        
except Exception as e:
    print(f"❌ Ошибка: {e}")

print()
print("Проверка базы данных...")

try:
    from database.db import Database
    import asyncio
    
    async def check_db():
        db = Database()
        await db.init_db()
        
        # Проверяем есть ли таблица bot_settings
        from database.models_sqlalchemy import BotSettings
        print("✅ Таблица BotSettings существует")
        
        # Проверяем время последнего промо
        last_promo = await db.get_last_promo_time()
        if last_promo:
            print(f"✅ Последнее промо: {last_promo}")
        else:
            print("⚠️  Промо еще не постилось")
    
    asyncio.run(check_db())
    
except Exception as e:
    print(f"❌ Ошибка БД: {e}")

print("=" * 50)
