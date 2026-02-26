#!/usr/bin/env python3
"""
Тест юзербота - проверка авторизации и отправки сообщений
"""
import asyncio
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
import os
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv('USERBOT_API_ID', '32422733'))
API_HASH = os.getenv('USERBOT_API_HASH', '2bf5f1ca6e469c98e4f7d0df0470fe78')
PHONE = os.getenv('USERBOT_PHONE', '+959751813314')

async def test_userbot():
    """Тестируем юзербота"""
    print("🔍 Проверяю юзербота...\n")
    
    client = TelegramClient('promo_session', API_ID, API_HASH)
    
    try:
        await client.connect()
        print("✅ Подключение установлено")
        
        # Проверяем авторизацию
        if not await client.is_user_authorized():
            print("❌ Сессия не авторизована!")
            print("📱 Запускаю авторизацию...")
            
            await client.send_code_request(PHONE)
            code = input('Введи код из SMS: ')
            
            try:
                await client.sign_in(PHONE, code)
            except SessionPasswordNeededError:
                password = input('Введи пароль 2FA: ')
                await client.sign_in(password=password)
            
            print("✅ Авторизация успешна!")
        else:
            print("✅ Сессия авторизована")
        
        # Получаем информацию о пользователе
        me = await client.get_me()
        print(f"\n👤 Информация об аккаунте:")
        print(f"   Имя: {me.first_name}")
        if me.last_name:
            print(f"   Фамилия: {me.last_name}")
        if me.username:
            print(f"   Username: @{me.username}")
        print(f"   ID: {me.id}")
        print(f"   Телефон: {me.phone}")
        
        # Получаем список диалогов
        print(f"\n📋 Твои последние 10 чатов:")
        dialogs = await client.get_dialogs(limit=10)
        
        for i, dialog in enumerate(dialogs, 1):
            chat_type = "👤" if dialog.is_user else "👥" if dialog.is_group else "📢"
            print(f"{i}. {chat_type} {dialog.name}")
            if dialog.entity.username:
                print(f"   @{dialog.entity.username}")
        
        print(f"\n✅ Юзербот работает!")
        print(f"\n💡 Теперь:")
        print(f"1. Добавь группы в TARGET_GROUPS в файле promo_userbot.py")
        print(f"2. Запусти: python3 promo_userbot.py")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        await client.disconnect()

if __name__ == '__main__':
    asyncio.run(test_userbot())
