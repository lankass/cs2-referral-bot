#!/usr/bin/env python3
"""Проверка статуса Telegram аккаунта"""
import asyncio
from telethon import TelegramClient
from telethon.errors import UserDeactivatedBanError, AuthKeyUnregisteredError
import os
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv('USERBOT_API_ID', '32422733'))
API_HASH = os.getenv('USERBOT_API_HASH', '2bf5f1ca6e469c98e4f7d0df0470fe78')
SESSION_FILE = 'userbot_session'

async def check_account():
    """Проверить аккаунт"""
    client = TelegramClient(SESSION_FILE, API_ID, API_HASH)
    
    try:
        await client.connect()
        
        if not await client.is_user_authorized():
            print("❌ Сессия не авторизована!")
            print("Запусти: python3 login_userbot.py")
            return
        
        # Получаем информацию об аккаунте
        me = await client.get_me()
        
        print("✅ АККАУНТ АКТИВЕН\n")
        print(f"👤 Имя: {me.first_name}")
        if me.last_name:
            print(f"   Фамилия: {me.last_name}")
        if me.username:
            print(f"   Username: @{me.username}")
        print(f"   ID: {me.id}")
        print(f"   Телефон: {me.phone}")
        print(f"   Бот: {'Да' if me.bot else 'Нет'}")
        print(f"   Верифицирован: {'Да' if me.verified else 'Нет'}")
        print(f"   Ограничен: {'Да' if me.restricted else 'Нет'}")
        
        if me.restricted:
            print("\n⚠️  АККАУНТ ОГРАНИЧЕН!")
            print("Причина: Возможно спам или нарушение правил")
            print("Решение: Используй другой аккаунт")
        
        # Проверяем можем ли отправлять сообщения
        print("\n📊 Проверка возможностей:")
        
        # Пробуем получить диалоги
        try:
            dialogs = await client.get_dialogs(limit=5)
            print(f"✅ Доступ к диалогам: Да ({len(dialogs)} диалогов)")
        except Exception as e:
            print(f"❌ Доступ к диалогам: Нет ({e})")
        
        # Проверяем статус спам-фильтра
        try:
            # Пробуем отправить сообщение самому себе
            await client.send_message('me', '🔍 Тест отправки сообщений')
            print("✅ Отправка сообщений: Работает")
            
            # Удаляем тестовое сообщение
            messages = await client.get_messages('me', limit=1)
            if messages:
                await messages[0].delete()
        except Exception as e:
            print(f"❌ Отправка сообщений: Ошибка ({e})")
        
        print("\n💡 Рекомендации:")
        if me.restricted:
            print("• Используй другой номер телефона")
            print("• Создай новую сессию: python3 login_userbot.py")
        else:
            print("• Аккаунт в порядке")
            print("• Вступи в группы перед рассылкой")
            print("• Используй задержки 2-3 минуты")
        
    except UserDeactivatedBanError:
        print("❌ АККАУНТ ЗАБАНЕН!")
        print("Telegram заблокировал этот аккаунт")
        print("Используй другой номер телефона")
    except AuthKeyUnregisteredError:
        print("❌ Сессия недействительна!")
        print("Создай новую: python3 login_userbot.py")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        await client.disconnect()

if __name__ == '__main__':
    asyncio.run(check_account())
