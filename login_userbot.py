#!/usr/bin/env python3
"""
Авторизация юзербота и сохранение сессии
"""
import asyncio
from telethon import TelegramClient

API_ID = 32422733
API_HASH = '2bf5f1ca6e469c98e4f7d0df0470fe78'
PHONE = '+959751813314'

async def login():
    """Авторизация"""
    print("🔐 Авторизация юзербота...")
    print(f"📱 Телефон: {PHONE}\n")
    
    # Используем файл сессии
    client = TelegramClient('userbot_session', API_ID, API_HASH)
    
    await client.start(phone=PHONE)
    
    me = await client.get_me()
    print(f"\n✅ Авторизация успешна!")
    print(f"👤 Аккаунт: {me.first_name} (ID: {me.id})")
    if me.username:
        print(f"   Username: @{me.username}")
    
    print(f"\n✅ Сессия сохранена в userbot_session.session")
    print(f"\n� Теперь можно запускать юзербота без SMS!")
    
    await client.disconnect()

if __name__ == '__main__':
    asyncio.run(login())
