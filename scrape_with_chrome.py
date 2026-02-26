#!/usr/bin/env python3
"""
Парсинг групп через Chrome DevTools MCP
"""
import subprocess
import json
import time

# ID каналов с первой страницы CSGO
CHANNEL_IDS = [
    (3781850820, "Чат CS2 NEWS"),
    (3949097925, "CS2NEWS"),
    (4917702189, "ONLY CS2"),
    (6551267253, "Закулисье CS2"),
    (3731205687, "CSGORUN"),
    (3494092887, "Counter-Strike 2 | Скины"),
    (3323051811, "Новости КС 2"),
    (3574379379, "CS2 AFK"),
    (5248805904, "SKINBOX"),
    (5573536584, "НАШ КС"),
    (3825327459, "ZEUS CS:GO"),
    (6572978838, "Подвал CS"),
    (4696199847, "NAME CS2"),
    (3681030942, "Dota 2 | CS:GO"),
    (4983524439, "HUSH x CS2"),
    (5897663910, "Инсулиновые дебри"),
    (4450890504, "ПРОГНОЗЫ КС 2"),
    (4976207022, "Телевизор с новостями"),
    (4447769382, "csgoppa"),
    (5916899622, "CSGOPositive"),
]

print("""
╔══════════════════════════════════════════════════════════╗
║          ПАРСИНГ ГРУПП ЧЕРЕЗ CHROME DEVTOOLS            ║
╚══════════════════════════════════════════════════════════╝
""")

all_groups = []
chats = []

for i, (channel_id, name) in enumerate(CHANNEL_IDS, 1):
    print(f"[{i}/{len(CHANNEL_IDS)}] {name}...")
    
    url = f"https://tgramsearch.com/join/{channel_id}"
    
    # Открываем страницу (используй Chrome DevTools вручную)
    print(f"  Открой в браузере: {url}")
    print(f"  Нажми Enter когда страница загрузится...")
    input()
    
    # Здесь нужно вручную извлечь username
    username = input("  Введи @username (или пропусти): ").strip()
    
    if username and username.startswith('@'):
        is_chat = 'чат' in name.lower() or 'chat' in name.lower()
        
        group = {
            'username': username,
            'title': name,
            'is_chat': is_chat
        }
        
        all_groups.append(group)
        
        if is_chat:
            chats.append(group)
            print(f"  ✅ ЧАТ: {username}")
        else:
            print(f"  📢 Канал: {username}")
    
    print()

# Выводим результаты
print("\n" + "="*60)
print(f"📊 ВСЕГО: {len(all_groups)}")
print(f"💬 ЧАТОВ: {len(chats)}")
print("="*60 + "\n")

if chats:
    print("💬 ЧАТЫ ДЛЯ promo_userbot.py:\n")
    print("TARGET_GROUPS = [")
    for chat in chats:
        print(f"    '{chat['username']}',  # {chat['title']}")
    print("]\n")

if all_groups:
    print("\n📋 ВСЕ:\n")
    print("TARGET_GROUPS = [")
    for group in all_groups:
        type_label = "ЧАТ" if group['is_chat'] else "Канал"
        print(f"    '{group['username']}',  # {type_label}: {group['title']}")
    print("]\n")
    
    # Сохраняем
    with open('scraped_groups.txt', 'w', encoding='utf-8') as f:
        f.write("# Группы с tgramsearch.com\n\n")
        f.write("TARGET_GROUPS = [\n")
        for group in all_groups:
            type_label = "ЧАТ" if group['is_chat'] else "Канал"
            f.write(f"    '{group['username']}',  # {type_label}: {group['title']}\n")
        f.write("]\n")
    
    print("💾 Сохранено в scraped_groups.txt")
