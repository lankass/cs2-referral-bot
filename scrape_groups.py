#!/usr/bin/env python3
"""
Скрипт для извлечения @username групп с tgramsearch.com
"""
import asyncio
from playwright.async_api import async_playwright
import re

# ID каналов с первой страницы поиска CSGO
CHANNEL_IDS = [
    3949097925,  # CS2NEWS | Counter-Strike 2
    4917702189,  # ONLY CS2 · Counter-Strike 2
    6551267253,  # Закулисье CS2
    3731205687,  # CSGORUN
    3494092887,  # Counter-Strike 2 | Скины csgo x
    3323051811,  # Новости КС 2 | Counter Strike 2
    3574379379,  # CS2 AFK | Новости CS2
    5248805904,  # SKINBOX | CS2
    5573536584,  # НАШ КС | CIS NEWS
    3825327459,  # ZEUS CS:GO | Начинаем новый путь
    6572978838,  # Подвал CS | Все о ТИР-2 сцене
    4696199847,  # NAME CS2
    3781850820,  # Чат CS2 NEWS
    3681030942,  # Dota 2 | CS:GO
    4983524439,  # HUSH x CS2
    5897663910,  # Инсулиновые дебри
    4450890504,  # ПРОГНОЗЫ КС 2 | Counter Strike 2
    4976207022,  # Телевизор с новостями | CS2
    4447769382,  # csgoppa
    5916899622,  # CSGOPositive Официальный!
    5535259131,  # Market.CSGO
    6139501884,  # made in csgo
    3870988104,  # CS2 HS | Новости Counter-Strike
    4669403865,  # DosiaXGod | CS2
]


async def extract_username(page, channel_id):
    """Извлечь @username канала"""
    try:
        url = f'https://tgramsearch.com/join/{channel_id}'
        await page.goto(url, wait_until='domcontentloaded', timeout=10000)
        
        # Ждём загрузки
        await asyncio.sleep(2)
        
        # Ищем ссылку tg://resolve?domain=
        link = await page.query_selector('a[href^="tg://resolve?domain="]')
        
        if link:
            href = await link.get_attribute('href')
            match = re.search(r'domain=([a-zA-Z0-9_]+)', href)
            if match:
                username = f'@{match.group(1)}'
                
                # Получаем название
                title_elem = await page.query_selector('h1')
                title = await title_elem.inner_text() if title_elem else 'Unknown'
                
                # Проверяем тип (канал или чат)
                is_chat = 'чат' in title.lower() or 'chat' in title.lower()
                
                return {
                    'username': username,
                    'title': title.strip(),
                    'is_chat': is_chat,
                    'id': channel_id
                }
        
        return None
        
    except Exception as e:
        print(f"  ❌ Ошибка {channel_id}: {e}")
        return None


async def main():
    print("""
╔══════════════════════════════════════════════════════════╗
║          ИЗВЛЕЧЕНИЕ @USERNAME С TGRAMSEARCH             ║
╚══════════════════════════════════════════════════════════╝
""")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        all_groups = []
        chats = []
        
        for i, channel_id in enumerate(CHANNEL_IDS, 1):
            print(f"[{i}/{len(CHANNEL_IDS)}] Обрабатываю {channel_id}...")
            
            result = await extract_username(page, channel_id)
            
            if result:
                all_groups.append(result)
                
                if result['is_chat']:
                    chats.append(result)
                    print(f"  ✅ ЧАТ: {result['username']} - {result['title']}")
                else:
                    print(f"  📢 Канал: {result['username']} - {result['title']}")
            
            await asyncio.sleep(1)
        
        await browser.close()
        
        # Выводим результаты
        print("\n" + "="*60)
        print(f"📊 ВСЕГО: {len(all_groups)}")
        print(f"💬 ЧАТОВ: {len(chats)}")
        print(f"📢 КАНАЛОВ: {len(all_groups) - len(chats)}")
        print("="*60 + "\n")
        
        if chats:
            print("💬 ЧАТЫ ДЛЯ promo_userbot.py:\n")
            print("TARGET_GROUPS = [")
            for chat in chats:
                print(f"    '{chat['username']}',  # {chat['title']}")
            print("]\n")
        
        if all_groups:
            print("\n📋 ВСЕ (КАНАЛЫ + ЧАТЫ):\n")
            print("TARGET_GROUPS = [")
            for group in all_groups:
                type_label = "ЧАТ" if group['is_chat'] else "Канал"
                print(f"    '{group['username']}',  # {type_label}: {group['title']}")
            print("]\n")
            
            # Сохраняем в файл
            with open('scraped_groups.txt', 'w', encoding='utf-8') as f:
                f.write("# Группы с tgramsearch.com\n\n")
                f.write("# ТОЛЬКО ЧАТЫ:\n")
                f.write("TARGET_GROUPS = [\n")
                for chat in chats:
                    f.write(f"    '{chat['username']}',  # {chat['title']}\n")
                f.write("]\n\n")
                
                f.write("# ВСЕ (КАНАЛЫ + ЧАТЫ):\n")
                f.write("# TARGET_GROUPS = [\n")
                for group in all_groups:
                    type_label = "ЧАТ" if group['is_chat'] else "Канал"
                    f.write(f"#     '{group['username']}',  # {type_label}: {group['title']}\n")
                f.write("# ]\n")
            
            print("💾 Список сохранён в scraped_groups.txt")


if __name__ == '__main__':
    asyncio.run(main())
