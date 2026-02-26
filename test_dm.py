#!/usr/bin/env python3
"""
Тест отправки сообщения в личку
"""
import asyncio
from telethon import TelegramClient
import os
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv('USERBOT_API_ID', '32422733'))
API_HASH = os.getenv('USERBOT_API_HASH', '2bf5f1ca6e469c98e4f7d0df0470fe78')
SESSION_FILE = 'userbot_session'

# Твой username
YOUR_USERNAME = '@lankastar'

# Тестовое сообщение
TEST_MESSAGE = """
💎 Халява для CS2 игроков!

Зови 5 друзей → получаешь скин
Все автоматом, без обмана ✅

Бот: @LankaSkins_bot
Новости CS2: @LankaCS2

---
Это тестовое сообщение от юзербота
"""


async def send_test_dm():
    client = TelegramClient(SESSION_FILE, API_ID, API_HASH)
    
    try:
        await client.connect()
        
        if not await client.is_user_authorized():
            print("❌ Сессия не авторизована!")
            return
        
        print("✅ Юзербот подключен!")
        
        me = await client.get_me()
        print(f"👤 Аккаунт: {me.first_name} (ID: {me.id})")
        
        print(f"\n📤 Отправляю тестовое сообщение пользователю {YOUR_USERNAME}...")
        
        # Отправляем сообщение по username
        await client.send_message(YOUR_USERNAME, TEST_MESSAGE)
        
        print("✅ Сообщение отправлено!")
        print("\n🔍 Проверь личные сообщения в Telegram")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await client.disconnect()


if __name__ == '__main__':
    print("""
╔══════════════════════════════════════════════════════════╗
║          ТЕСТ ОТПРАВКИ В ЛИЧКУ                          ║
╚══════════════════════════════════════════════════════════╝
""")
    
    asyncio.run(send_test_dm())
