#!/usr/bin/env python3
"""
СРОЧНЫЙ ФИКС: Устанавливает время последнего промо в базу данных
чтобы промо не постилось 24 часа
"""
import sys
import os
import asyncio
from datetime import datetime

# Добавляем путь к проекту
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db import Database

async def main():
    print("=" * 50)
    print("ФИКС СПАМА ПРОМО")
    print("=" * 50)
    print()
    
    db = Database()
    await db.init_db()
    
    # Проверяем текущее время последнего промо
    last_promo = await db.get_last_promo_time()
    
    if last_promo:
        print(f"⚠️  Текущее время последнего промо: {last_promo}")
        print()
        response = input("Установить СЕЙЧАС как время последнего промо? (y/n): ")
        if response.lower() != 'y':
            print("Отменено")
            return
    else:
        print("ℹ️  Время последнего промо не установлено")
        print()
    
    # Устанавливаем текущее время
    now = datetime.now()
    await db.set_last_promo_time(now)
    
    print(f"✅ Установлено время последнего промо: {now}")
    print()
    print("Теперь промо НЕ будет постится 24 часа!")
    print()
    
    # Проверяем
    check = await db.get_last_promo_time()
    if check:
        print(f"✅ Проверка: {check}")
    else:
        print("❌ Ошибка: не удалось установить время")

if __name__ == "__main__":
    asyncio.run(main())
