#!/usr/bin/env python3
"""
Скрипт для получения списка групп в которых состоит юзербот
"""
import asyncio
from telethon import TelegramClient
from telethon.tl.types import Channel, Chat
import os
from dotenv import load_dotenv

load_dotenv()

# Настройки из .env
API_ID = int(os.getenv('USERBOT_API_ID', '32422733'))
API_HASH = os.getenv('USERBOT_API_HASH', '2bf5f1ca6e469c98e4f7d0df0470fe78')
SESSION_FILE = 'userbot_session'


async def list_my_groups():
    """Получить список групп в которых состоит юзербот"""
    client = TelegramClient(SESSION_FILE, API_ID, API_HASH)
    
    try:
        await client.connect()
        
        if not await client.is_user_authorized():
            print("❌ Сессия не авторизована!")
            print("📱 Запусти: python3 login_userbot.py")
            return
        
        print("✅ Юзербот подключен!")
        me = await client.get_me()
        print(f"👤 Аккаунт: {me.first_name} (ID: {me.id})\n")
        
        print("🔍 Получаю список диалогов...\n")
        
        all_groups = []
        
        # Получаем все диалоги
        async for dialog in client.iter_dialogs():
            entity = dialog.entity
            
            # Фильтруем только группы и супергруппы
            if isinstance(entity, (Chat, Channel)):
                # Пропускаем каналы (broadcast=True)
                if isinstance(entity, Channel) and entity.broadcast:
                    continue
                
                # Получаем username
                username = f"@{entity.username}" if entity.username else None
                
                group_info = {
                    'id': entity.id,
                    'title': entity.title,
                    'username': username,
                    'members': getattr(entity, 'participants_count', 'N/A'),
                }
                
                all_groups.append(group_info)
                
                print(f"✅ {entity.title}")
                if username:
                    print(f"   {username}")
                print(f"   Участников: {group_info['members']}")
                print(f"   ID: {entity.id}")
                print()
        
        # Выводим итоги
        print("\n" + "="*60)
        print(f"📊 ВСЕГО ГРУПП: {len(all_groups)}")
        print("="*60 + "\n")
        
        if all_groups:
            print("📋 СПИСОК ДЛЯ promo_userbot.py:\n")
            print("TARGET_GROUPS = [")
            
            for group in all_groups:
                if group['username']:
                    print(f"    '{group['username']}',  # {group['title']} ({group['members']} чел.)")
                else:
                    print(f"    {group['id']},  # {group['title']} ({group['members']} чел.) - без username")
            
            print("]\n")
            
            # Сохраняем в файл
            with open('my_groups.txt', 'w', encoding='utf-8') as f:
                f.write("# Группы в которых состоит юзербот\n\n")
                f.write("TARGET_GROUPS = [\n")
                for group in all_groups:
                    if group['username']:
                        f.write(f"    '{group['username']}',  # {group['title']} ({group['members']} чел.)\n")
                    else:
                        f.write(f"    {group['id']},  # {group['title']} ({group['members']} чел.) - без username\n")
                f.write("]\n")
            
            print("💾 Список сохранён в my_groups.txt")
            
            # Фильтруем CS2/CSGO группы
            cs_keywords = ['cs2', 'csgo', 'cs:go', 'counter', 'strike', 'кс', 'киберспорт', 'gaming', 'game']
            cs_groups = []
            
            for group in all_groups:
                title_lower = group['title'].lower()
                if any(keyword in title_lower for keyword in cs_keywords):
                    cs_groups.append(group)
            
            if cs_groups:
                print("\n" + "="*60)
                print(f"🎮 CS2/CSGO ГРУППЫ: {len(cs_groups)}")
                print("="*60 + "\n")
                
                print("TARGET_GROUPS = [")
                for group in cs_groups:
                    if group['username']:
                        print(f"    '{group['username']}',  # {group['title']} ({group['members']} чел.)")
                    else:
                        print(f"    {group['id']},  # {group['title']} ({group['members']} чел.) - без username")
                print("]\n")
        else:
            print("⚠️ Юзербот не состоит ни в одной группе!")
            print("\nЧто делать:")
            print("1. Открой Telegram на телефоне")
            print("2. Найди CS2/CSGO группы через поиск")
            print("3. Вступи в них")
            print("4. Запусти этот скрипт снова")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await client.disconnect()


if __name__ == '__main__':
    print("""
╔══════════════════════════════════════════════════════════╗
║          МОИ ГРУППЫ В TELEGRAM                          ║
╚══════════════════════════════════════════════════════════╝
""")
    
    asyncio.run(list_my_groups())
