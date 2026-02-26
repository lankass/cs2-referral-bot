#!/usr/bin/env python3
"""
Юзербот для отправки промо через Telethon
"""

from telethon import TelegramClient
from telethon.tl.types import Channel, Chat
import asyncio
import random

# Настройки (получи на https://my.telegram.org)
API_ID = 0  # Твой API ID
API_HASH = ""  # Твой API Hash
SESSION_NAME = "promo_session"

# Список чатов для промо
TARGET_CHATS = [
    # Telegram каналы/группы (username или ID)
    # '@csgo_news',
    # '@cs2news',
    # -1001234567890,
]

# Промо-тексты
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
Канал: @LankaCS2

#CS2 #CSGO #скины""",

    """🔥 МАМКИНЫ СКИНЕРЫ, СЮДА!

Устал просить у мамы на скины? Есть решение!

@LankaSkins_bot - зовешь 5 друзей, получаешь скин

Все автоматом, без геморроя ✅
Канал: @LankaCS2

#CS2 #скины #халява""",

    """💰 СКИНЫ ЗА ВОЗДУХ?!

Да, это реально работает 🤯

Что нужно:
→ 5 друзей
→ 2 минуты времени
→ Скин у тебя в кармане! 🎯

Бот: @LankaSkins_bot
Канал: @LankaCS2""",

    """Кстати, нашел бот где можно нафармить скин за рефералов 👀

@LankaSkins_bot - зовешь 5 челов, получаешь скин

Сам проверил, работает 🔥
Канал: @LankaCS2"""
]

async def send_promo():
    """Отправить промо через юзербота"""
    
    if API_ID == 0 or not API_HASH:
        print("❌ Настрой API_ID и API_HASH!")
        print("Получи их на https://my.telegram.org")
        return
    
    if not TARGET_CHATS:
        print("❌ Список чатов пуст!")
        print("Добавь каналы/группы в TARGET_CHATS")
        return
    
    # Создаем клиент
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    
    await client.start()
    
    me = await client.get_me()
    print(f"✅ Авторизован как: {me.first_name}")
    print(f"📢 Начинаю отправку в {len(TARGET_CHATS)} чатов...\n")
    
    success = 0
    failed = 0
    
    for chat in TARGET_CHATS:
        try:
            # Выбираем случайный текст
            promo_text = random.choice(PROMO_TEXTS)
            
            print(f"📤 Отправляю в {chat}...", end=" ")
            
            await client.send_message(
                entity=chat,
                message=promo_text
            )
            
            print("✅ Успешно!")
            success += 1
            
            # Задержка между отправками (30-60 сек)
            delay = random.randint(30, 60)
            print(f"⏳ Жду {delay} секунд...\n")
            await asyncio.sleep(delay)
            
        except Exception as e:
            print(f"❌ Ошибка: {e}\n")
            failed += 1
    
    print(f"\n📊 Результаты:")
    print(f"✅ Успешно: {success}")
    print(f"❌ Ошибок: {failed}")
    
    await client.disconnect()

async def test_send():
    """Тестовая отправка себе"""
    
    if API_ID == 0 or not API_HASH:
        print("❌ Настрой API_ID и API_HASH!")
        print("Получи их на https://my.telegram.org")
        return
    
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    
    await client.start()
    
    me = await client.get_me()
    print(f"✅ Авторизован как: {me.first_name}")
    print(f"🧪 Тестовая отправка себе...\n")
    
    promo_text = PROMO_TEXTS[0]
    
    try:
        await client.send_message(
            entity='me',  # Отправляем себе
            message=promo_text
        )
        print("✅ Тест успешен! Проверь Избранное")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    
    await client.disconnect()

async def find_chats():
    """Найти доступные чаты"""
    
    if API_ID == 0 or not API_HASH:
        print("❌ Настрой API_ID и API_HASH!")
        return
    
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    
    await client.start()
    
    me = await client.get_me()
    print(f"✅ Авторизован как: {me.first_name}")
    print(f"🔍 Ищу доступные чаты...\n")
    
    print("📱 КАНАЛЫ И ГРУППЫ:")
    
    async for dialog in client.iter_dialogs():
        entity = dialog.entity
        
        # Пропускаем личные чаты
        if not isinstance(entity, (Channel, Chat)):
            continue
        
        # Получаем информацию
        title = dialog.title
        
        if hasattr(entity, 'username') and entity.username:
            username = f"@{entity.username}"
        else:
            username = f"ID: {entity.id}"
        
        entity_type = "Канал" if isinstance(entity, Channel) and entity.broadcast else "Группа"
        
        print(f"  • {title} ({username}) - {entity_type}")
    
    await client.disconnect()

if __name__ == '__main__':
    print("═══════════════════════════════════════")
    print("📢 ЮЗЕРБОТ ДЛЯ ПРОМО (Telethon)")
    print("═══════════════════════════════════════\n")
    
    print("Выбери режим:")
    print("1. Тестовая отправка (себе в Избранное)")
    print("2. Найти доступные чаты")
    print("3. Отправка во все чаты")
    print("4. Выход\n")
    
    choice = input("Твой выбор (1-4): ")
    
    if choice == "1":
        print("\n🧪 Запускаю тест...\n")
        asyncio.run(test_send())
    elif choice == "2":
        print("\n🔍 Ищу чаты...\n")
        asyncio.run(find_chats())
    elif choice == "3":
        print("\n⚠️  ВНИМАНИЕ!")
        print("Массовая рассылка может привести к бану аккаунта!")
        print("Убедись что:")
        print("- Настроил API_ID и API_HASH")
        print("- Добавил чаты в TARGET_CHATS")
        print("- Проверил правила чатов")
        print("- Готов к возможным банам\n")
        
        confirm = input("Продолжить? (yes/no): ")
        
        if confirm.lower() == "yes":
            print("\n📢 Запускаю рассылку...\n")
            asyncio.run(send_promo())
        else:
            print("❌ Отменено")
    else:
        print("👋 Пока!")
