#!/usr/bin/env python3
"""
Автопоиск игровых чатов для промо (Telethon)
"""

from telethon import TelegramClient
from telethon.tl.types import Channel, Chat
import asyncio

# Настройки
API_ID = 0
API_HASH = ""
SESSION_NAME = "promo_session"

# Ключевые слова для поиска
KEYWORDS = [
    'cs2', 'csgo', 'counter-strike', 'контр-страйк',
    'скины', 'skins', 'халява', 'раздача',
    'gaming', 'игры', 'геймеры', 'киберспорт',
    'steam', 'valve', 'трейдинг', 'trading'
]

async def find_gaming_chats():
    """Найти игровые чаты"""
    
    if API_ID == 0 or not API_HASH:
        print("❌ Настрой API_ID и API_HASH!")
        return
    
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    
    await client.start()
    
    me = await client.get_me()
    print(f"✅ Авторизован как: {me.first_name}")
    print(f"🔍 Ищу игровые чаты...\n")
    
    found_chats = []
    
    # Проходим по всем диалогам
    async for dialog in client.iter_dialogs():
        entity = dialog.entity
        
        # Пропускаем личные чаты
        if not isinstance(entity, (Channel, Chat)):
            continue
        
        title = dialog.title.lower() if dialog.title else ""
        
        # Ищем совпадения
        for keyword in KEYWORDS:
            if keyword in title:
                # Получаем информацию
                if hasattr(entity, 'username') and entity.username:
                    username = f"@{entity.username}"
                else:
                    username = None
                
                entity_type = "Канал" if isinstance(entity, Channel) and entity.broadcast else "Группа"
                
                # Пытаемся получить количество участников
                try:
                    if isinstance(entity, Channel):
                        full = await client.get_entity(entity)
                        members = getattr(full, 'participants_count', 'N/A')
                    else:
                        members = 'N/A'
                except:
                    members = 'N/A'
                
                chat_info = {
                    'title': dialog.title,
                    'username': username,
                    'id': entity.id,
                    'type': entity_type,
                    'members': members,
                    'keyword': keyword
                }
                
                if chat_info not in found_chats:
                    found_chats.append(chat_info)
                break
    
    # Выводим результаты
    if found_chats:
        print(f"🎯 Найдено {len(found_chats)} подходящих чатов:\n")
        
        print("=" * 80)
        for i, chat in enumerate(found_chats, 1):
            print(f"\n{i}. {chat['title']}")
            print(f"   Тип: {chat['type']}")
            print(f"   Username: {chat['username'] or 'Нет'}")
            print(f"   ID: {chat['id']}")
            print(f"   Участников: {chat['members']}")
            print(f"   Найдено по: {chat['keyword']}")
        print("\n" + "=" * 80)
        
        # Сохраняем в файл
        with open('found_chats.txt', 'w', encoding='utf-8') as f:
            f.write("# Найденные игровые чаты\n")
            f.write("# Скопируй нужные в TARGET_CHATS\n\n")
            f.write("TARGET_CHATS = [\n")
            
            for chat in found_chats:
                if chat['username']:
                    f.write(f"    '{chat['username']}',  # {chat['title']}\n")
                else:
                    f.write(f"    {chat['id']},  # {chat['title']}\n")
            
            f.write("]\n")
        
        print(f"\n✅ Список сохранен в found_chats.txt")
        
    else:
        print("❌ Подходящих чатов не найдено")
        print("Попробуй:")
        print("- Вступить в больше игровых чатов")
        print("- Изменить ключевые слова в KEYWORDS")
    
    await client.disconnect()

async def search_public_chats():
    """Поиск публичных чатов"""
    
    if API_ID == 0 or not API_HASH:
        print("❌ Настрой API_ID и API_HASH!")
        return
    
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    
    await client.start()
    
    me = await client.get_me()
    print(f"✅ Авторизован как: {me.first_name}")
    print(f"🔍 Ищу публичные чаты...\n")
    
    search_queries = ['cs2', 'csgo', 'counter strike', 'скины cs2']
    
    for query in search_queries:
        print(f"🔎 Поиск: {query}")
        
        try:
            # Поиск через Telegram
            result = await client.get_entity(query)
            
            if hasattr(result, 'title'):
                username = f"@{result.username}" if hasattr(result, 'username') and result.username else result.id
                print(f"  • {result.title} ({username})")
            
        except Exception as e:
            print(f"  ❌ Ошибка: {e}")
        
        await asyncio.sleep(2)
    
    await client.disconnect()

if __name__ == '__main__':
    print("═══════════════════════════════════════")
    print("🔍 АВТОПОИСК ИГРОВЫХ ЧАТОВ (Telethon)")
    print("═══════════════════════════════════════\n")
    
    print("Выбери режим:")
    print("1. Найти среди моих чатов")
    print("2. Поиск публичных чатов")
    print("3. Выход\n")
    
    choice = input("Твой выбор (1-3): ")
    
    if choice == "1":
        print("\n🔍 Ищу среди твоих чатов...\n")
        asyncio.run(find_gaming_chats())
    elif choice == "2":
        print("\n🔍 Ищу публичные чаты...\n")
        asyncio.run(search_public_chats())
    else:
        print("👋 Пока!")
