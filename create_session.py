#!/usr/bin/env python3
"""
Создание сессии из Auth Key
"""
from telethon.sessions import StringSession
from telethon.crypto import AuthKey
from telethon import TelegramClient
import asyncio

# Твои данные
API_ID = 32422733
API_HASH = '2bf5f1ca6e469c98e4f7d0df0470fe78'
AUTH_KEY_HEX = 'b9698e957c47532a61c7715f9d707fb4eae3c477e4da563255edb5bf6078e8cc'
DC_ID = 5

async def create_session_from_auth_key():
    """Создать сессию из auth key"""
    print("🔧 Создаю сессию из Auth Key...")
    
    # Конвертируем hex в bytes
    auth_key_bytes = bytes.fromhex(AUTH_KEY_HEX)
    
    # Создаем AuthKey объект
    auth_key = AuthKey(data=auth_key_bytes)
    
    # Создаем StringSession
    string_session = StringSession()
    
    # Устанавливаем DC и auth key
    string_session.set_dc(DC_ID, '91.108.56.108', 443)
    string_session.auth_key = auth_key
    
    # Получаем строку сессии
    session_string = string_session.save()
    
    print(f"\n✅ Сессия создана!")
    print(f"\n📝 String Session:")
    print(session_string)
    
    # Проверяем что сессия работает
    print(f"\n🔍 Проверяю сессию...")
    
    client = TelegramClient(StringSession(session_string), API_ID, API_HASH)
    
    try:
        await client.connect()
        
        if await client.is_user_authorized():
            me = await client.get_me()
            print(f"\n✅ Сессия работает!")
            print(f"👤 Аккаунт: {me.first_name} (ID: {me.id})")
            if me.username:
                print(f"   Username: @{me.username}")
        else:
            print(f"\n❌ Сессия не авторизована")
        
        await client.disconnect()
        
    except Exception as e:
        print(f"\n❌ Ошибка проверки: {e}")
    
    return session_string

if __name__ == '__main__':
    session = asyncio.run(create_session_from_auth_key())
    
    print(f"\n💾 Сохрани эту строку в .env:")
    print(f"USERBOT_SESSION_STRING={session}")
