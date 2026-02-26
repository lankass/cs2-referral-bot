#!/usr/bin/env python3
"""
Скрипт для поиска CS2/CSGO групп в Telegram через юзербота
"""
import asyncio
from telethon import TelegramClient
from telethon.tl.functions.contacts import SearchRequest
from telethon.tl.types import Channel, Chat
import os
from dotenv import load_dotenv

load_dotenv()

# Настройки из .env
API_ID = int(os.getenv('USERBOT_API_ID', '32422733'))
API_HASH = os.getenv('USERBOT_API_HASH', '2bf5f1ca6e469c98e4f7d0df0470fe78')
SESSION_FILE = 'userbot_session'

# Поисковые запросы (РАСШИРЕННЫЙ список для русских групп)
SEARCH_QUERIES = [
    'CS2 чат',
    'CSGO чат',
    'Counter-Strike чат',
    'КС2 чат',
    'КС ГО чат',
    'CS2 обсуждение',
    'CSGO обсуждение',
    'CS2 игроки',
    'CSGO игроки',
    'CS2 русский',
    'CSGO русский',
    'киберспорт чат',
    'CS2 трейд',
    'CSGO трейд',
    'CS2 скины',
    'CSGO скины',
]


async def find_groups():
    """Найти группы через поиск Telegram"""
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
        
        all_groups = []
        seen_ids = set()
        
        for query in SEARCH_QUERIES:
            print(f"🔍 Ищу: '{query}'...")
            
            try:
                # Поиск через Telegram
                result = await client(SearchRequest(
                    q=query,
                    limit=50
                ))
                
                # Фильтруем только группы и супергруппы
                for chat in result.chats:
                    # Проверяем что это группа (не канал)
                    if isinstance(chat, (Chat, Channel)):
                        # Пропускаем каналы (broadcast=True)
                        if isinstance(chat, Channel) and chat.broadcast:
                            continue
                        
                        # Пропускаем дубликаты
                        if chat.id in seen_ids:
                            continue
                        
                        seen_ids.add(chat.id)
                        
                        # Получаем username
                        username = f"@{chat.username}" if chat.username else None
                        
                        # Проверяем что можем писать
                        try:
                            # Пытаемся получить права
                            full_chat = await client.get_entity(chat.id)
                            
                            group_info = {
                                'id': chat.id,
                                'title': chat.title,
                                'username': username,
                                'members': getattr(chat, 'participants_count', 'N/A'),
                            }
                            
                            all_groups.append(group_info)
                            
                            print(f"  ✅ {chat.title}")
                            if username:
                                print(f"     {username}")
                            print(f"     Участников: {group_info['members']}")
                            print()
                            
                        except Exception as e:
                            print(f"  ⚠️ {chat.title} - не доступна ({e})")
                
                # Задержка между запросами
                await asyncio.sleep(2)
                
            except Exception as e:
                print(f"  ❌ Ошибка поиска: {e}")
        
        # Выводим итоги
        print("\n" + "="*60)
        print(f"📊 НАЙДЕНО ГРУПП: {len(all_groups)}")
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
            with open('found_groups.txt', 'w', encoding='utf-8') as f:
                f.write("# Найденные CS2/CSGO группы\n\n")
                f.write("TARGET_GROUPS = [\n")
                for group in all_groups:
                    if group['username']:
                        f.write(f"    '{group['username']}',  # {group['title']} ({group['members']} чел.)\n")
                    else:
                        f.write(f"    {group['id']},  # {group['title']} ({group['members']} чел.) - без username\n")
                f.write("]\n")
            
            print("💾 Список сохранён в found_groups.txt")
        else:
            print("⚠️ Группы не найдены. Попробуй:")
            print("1. Вручную найти группы в Telegram")
            print("2. Вступить в них")
            print("3. Добавить их @username в promo_userbot.py")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await client.disconnect()


if __name__ == '__main__':
    print("""
╔══════════════════════════════════════════════════════════╗
║          ПОИСК CS2/CSGO ГРУПП В TELEGRAM                ║
╚══════════════════════════════════════════════════════════╝
""")
    
    asyncio.run(find_groups())
