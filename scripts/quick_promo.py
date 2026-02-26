#!/usr/bin/env python3
"""
Быстрая рассылка промо - все в одном скрипте
"""

from telethon import TelegramClient
from telethon.tl.types import Channel, Chat
import asyncio
import random

# ============================================
# НАСТРОЙКИ - ЗАПОЛНИ ЗДЕСЬ!
# ============================================

# Получи на https://my.telegram.org
API_ID = 32422733  # Твой API ID (число)
API_HASH = "2bf5f1ca6e469c98e4f7d0df0470fe78"  # Твой API Hash (строка)

# Чаты для промо (добавь свои после поиска)
TARGET_CHATS = [
    # Примеры:
    # '@csgo_news',
    # '@gaming_ru',
    # -1001234567890,
]

# ============================================
# ПРОМО-ТЕКСТЫ
# ============================================

PROMO_TEXTS = [
    """🎁 ХАЛЯВА! Бесплатные скины CS2!

Зови 5 друзей → получай скин до 10₽
Все автоматом, без развода 🔥

Бот: @LankaSkins_bot
Канал: @LankaCS2""",

    """💎 СКИНЫ CS2 НАХАЛЯВУ!

Короче, схема простая:
• Заходишь в бота @LankaSkins_bot
• Зовешь 5 друзей в канал
• Получаешь скин на 5-10 рублей
• Профит! 🎯

Без обмана, все автоматом ✅
Канал: @LankaCS2""",

    """Кстати, нашел бот где можно нафармить скин за рефералов 👀

@LankaSkins_bot - зовешь 5 челов, получаешь скин

Сам проверил, работает 🔥
Канал: @LankaCS2""",
]

# ============================================
# КОД
# ============================================

SESSION_NAME = "promo_session"

async def find_chats():
    """Найти игровые чаты"""
    print("🔍 Ищу игровые чаты среди твоих диалогов...\n")
    
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    await client.start()
    
    keywords = ['cs2', 'csgo', 'counter', 'скин', 'gaming', 'игр', 'steam', 'халяв']
    found = []
    
    async for dialog in client.iter_dialogs():
        entity = dialog.entity
        
        if not isinstance(entity, (Channel, Chat)):
            continue
        
        title = dialog.title.lower() if dialog.title else ""
        
        for keyword in keywords:
            if keyword in title:
                username = f"@{entity.username}" if hasattr(entity, 'username') and entity.username else entity.id
                entity_type = "Канал" if isinstance(entity, Channel) and entity.broadcast else "Группа"
                
                found.append({
                    'title': dialog.title,
                    'username': username,
                    'type': entity_type
                })
                break
    
    if found:
        print(f"✅ Найдено {len(found)} чатов:\n")
        for i, chat in enumerate(found, 1):
            print(f"{i}. {chat['title']} ({chat['username']}) - {chat['type']}")
        
        print("\n📝 Скопируй нужные username/ID в TARGET_CHATS в этом скрипте")
    else:
        print("❌ Игровых чатов не найдено")
        print("Вступи в игровые каналы/группы и запусти снова")
    
    await client.disconnect()

async def send_promo():
    """Отправить промо"""
    print("📢 Начинаю рассылку промо...\n")
    
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    await client.start()
    
    me = await client.get_me()
    print(f"✅ Авторизован: {me.first_name}\n")
    
    success = 0
    failed = 0
    
    for chat in TARGET_CHATS:
        try:
            promo_text = random.choice(PROMO_TEXTS)
            
            print(f"📤 Отправляю в {chat}...", end=" ")
            
            await client.send_message(chat, promo_text)
            
            print("✅")
            success += 1
            
            # Задержка 30-60 сек
            delay = random.randint(30, 60)
            print(f"⏳ Жду {delay} сек...\n")
            await asyncio.sleep(delay)
            
        except Exception as e:
            print(f"❌ {e}\n")
            failed += 1
    
    print(f"\n📊 Результат: ✅ {success} | ❌ {failed}")
    
    await client.disconnect()

async def test():
    """Тест - отправка себе"""
    print("🧪 Тестовая отправка себе в Избранное...\n")
    
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    await client.start()
    
    me = await client.get_me()
    print(f"✅ Авторизован: {me.first_name}\n")
    
    try:
        await client.send_message('me', PROMO_TEXTS[0])
        print("✅ Тест успешен! Проверь Избранное")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    
    await client.disconnect()

async def main():
    """Главная функция"""
    
    if API_ID == 0 or not API_HASH:
        print("❌ ОШИБКА: Настрой API_ID и API_HASH в скрипте!")
        print("Получи их на https://my.telegram.org")
        return
    
    print("═══════════════════════════════════════")
    print("🚀 БЫСТРАЯ РАССЫЛКА ПРОМО")
    print("═══════════════════════════════════════\n")
    
    print("Что делаем?")
    print("1. 🔍 Найти игровые чаты")
    print("2. 🧪 Тест (отправка себе)")
    print("3. 📢 РАССЫЛКА!")
    print("4. ❌ Выход\n")
    
    choice = input("Выбери (1-4): ")
    
    if choice == "1":
        await find_chats()
    elif choice == "2":
        await test()
    elif choice == "3":
        if not TARGET_CHATS:
            print("\n❌ TARGET_CHATS пуст! Сначала найди чаты (опция 1)")
        else:
            print(f"\n⚠️  Отправлю в {len(TARGET_CHATS)} чатов")
            confirm = input("Продолжить? (yes/no): ")
            if confirm.lower() == "yes":
                await send_promo()
    else:
        print("👋 Пока!")

if __name__ == '__main__':
    asyncio.run(main())
