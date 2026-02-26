#!/usr/bin/env python3
"""
Проверка статуса аккаунта через @SpamBot
"""
import asyncio
from telethon import TelegramClient
import os
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv('USERBOT_API_ID', '32422733'))
API_HASH = os.getenv('USERBOT_API_HASH', '2bf5f1ca6e469c98e4f7d0df0470fe78')
SESSION_FILE = 'userbot_session'


async def check_spam_status():
    client = TelegramClient(SESSION_FILE, API_ID, API_HASH)
    
    try:
        await client.connect()
        
        if not await client.is_user_authorized():
            print("❌ Сессия не авторизована!")
            return
        
        print("✅ Юзербот подключен!")
        
        me = await client.get_me()
        print(f"👤 Аккаунт: {me.first_name} (ID: {me.id})")
        print()
        
        print("📤 Отправляю запрос в @SpamBot...")
        
        # Отправляем команду /start в SpamBot
        await client.send_message('@SpamBot', '/start')
        
        print("✅ Команда отправлена!")
        print("\n⏳ Жду ответ от @SpamBot (5 секунд)...")
        await asyncio.sleep(5)
        
        # Получаем последние сообщения от SpamBot
        print("\n📥 Получаю ответ от @SpamBot...\n")
        
        messages = await client.get_messages('@SpamBot', limit=5)
        
        print("="*60)
        print("ОТВЕТ ОТ @SpamBot:")
        print("="*60)
        
        for msg in reversed(messages):
            if msg.text:
                print(f"\n{msg.text}")
                print("-"*60)
        
        print("\n💡 ИНСТРУКЦИЯ:")
        print("1. Если написано 'Good news...' - аккаунт НЕ ограничен")
        print("2. Если написано 'account is limited' - аккаунт ограничен")
        print("3. Если ограничен - жди 24-48 часов или используй другой аккаунт")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await client.disconnect()


if __name__ == '__main__':
    print("""
╔══════════════════════════════════════════════════════════╗
║          ПРОВЕРКА СТАТУСА ЧЕРЕЗ @SpamBot                ║
╚══════════════════════════════════════════════════════════╝
""")
    
    asyncio.run(check_spam_status())
