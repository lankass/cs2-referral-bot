#!/usr/bin/env python3
"""
Скрипт для отправки промо в каналы
⚠️ ИСПОЛЬЗОВАТЬ ОСТОРОЖНО! Можно получить бан за спам
"""

import asyncio
import sys
import os

# Добавляем корневую директорию в путь
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from aiogram import Bot
from aiogram.enums import ParseMode
from config.settings import BOT_TOKEN

# Список каналов для промо (добавь свои)
TARGET_CHANNELS = [
    # Примеры (замени на реальные):
    # '@csgo_news',
    # '@cs2news',
    # '@gaming_ru',
]

# Промо-тексты (выбери один или несколько)
PROMO_TEXTS = [
    """🎁 ХАЛЯВА! Бесплатные скины CS2!

Зови 5 друзей → получай скин до 10₽
Все автоматом, без развода 🔥

Бот: @LankaSkins_bot
Канал: @LankaCS2

#CS2 #скины #халява""",

    """💎 СКИНЫ CS2 НАХАЛЯВУ!

Короче, схема простая:
• Заходишь в бота @LankaSkins_bot
• Зовешь 5 друзей в канал
• Получаешь скин на 5-10 рублей
• Профит! 🎯

Без обмана, все автоматом ✅
Уже 200+ человек получили!

Канал с новостями: @LankaCS2

#CS2 #CSGO #скины #бесплатно""",

    """🔥 МАМКИНЫ СКИНЕРЫ, СЮДА!

Устал просить у мамы на скины? Есть решение!

Как работает:
1️⃣ Заходишь в бота @LankaSkins_bot
2️⃣ Получаешь свою реф-ссылку
3️⃣ Кидаешь 5 друзьям (или врагам, неважно)
4️⃣ Они подписываются на канал @LankaCS2
5️⃣ Ты получаешь скин на 5-10 рублей! 💰

✅ Все автоматом, без геморроя
✅ Без обмана, проверено лично
✅ Уже 200+ человек получили скины

Пока ты думаешь - другие уже фармят! 🚀

Бот: @LankaSkins_bot
Канал: @LankaCS2

#CS2 #CSGO #скины #халява #бесплатно #раздача"""
]

async def send_promo():
    """Отправить промо в каналы"""
    
    if not TARGET_CHANNELS:
        print("❌ Список каналов пуст!")
        print("Добавь каналы в TARGET_CHANNELS")
        return
    
    bot = Bot(token=BOT_TOKEN)
    
    print(f"📢 Начинаю отправку промо в {len(TARGET_CHANNELS)} каналов...\n")
    
    # Выбираем первый текст (можно сделать рандом)
    promo_text = PROMO_TEXTS[0]
    
    success = 0
    failed = 0
    
    for channel in TARGET_CHANNELS:
        try:
            print(f"📤 Отправляю в {channel}...", end=" ")
            
            await bot.send_message(
                chat_id=channel,
                text=promo_text,
                parse_mode=ParseMode.HTML
            )
            
            print("✅ Успешно!")
            success += 1
            
            # Задержка между отправками (чтобы не забанили)
            await asyncio.sleep(5)
            
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            failed += 1
    
    print(f"\n📊 Результаты:")
    print(f"✅ Успешно: {success}")
    print(f"❌ Ошибок: {failed}")
    
    await bot.session.close()

async def test_send():
    """Тестовая отправка в свой канал"""
    
    test_channel = "@LankaCS2"  # Твой канал для теста
    
    bot = Bot(token=BOT_TOKEN)
    
    print(f"🧪 Тестовая отправка в {test_channel}...\n")
    
    promo_text = PROMO_TEXTS[0]
    
    try:
        await bot.send_message(
            chat_id=test_channel,
            text=promo_text,
            parse_mode=ParseMode.HTML
        )
        print("✅ Тест успешен!")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    
    await bot.session.close()

if __name__ == '__main__':
    print("═══════════════════════════════════════")
    print("📢 ОТПРАВКА ПРОМО В КАНАЛЫ")
    print("═══════════════════════════════════════\n")
    
    print("Выбери режим:")
    print("1. Тестовая отправка (в свой канал)")
    print("2. Отправка во все каналы")
    print("3. Выход\n")
    
    choice = input("Твой выбор (1-3): ")
    
    if choice == "1":
        print("\n🧪 Запускаю тест...\n")
        asyncio.run(test_send())
    elif choice == "2":
        print("\n⚠️  ВНИМАНИЕ!")
        print("Массовая рассылка может привести к бану!")
        print("Убедись что:")
        print("- Добавил каналы в TARGET_CHANNELS")
        print("- Проверил правила каналов")
        print("- Готов к возможным банам\n")
        
        confirm = input("Продолжить? (yes/no): ")
        
        if confirm.lower() == "yes":
            print("\n📢 Запускаю рассылку...\n")
            asyncio.run(send_promo())
        else:
            print("❌ Отменено")
    else:
        print("👋 Пока!")
