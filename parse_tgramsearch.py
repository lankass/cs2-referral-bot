#!/usr/bin/env python3
"""
Парсер групп с tgramsearch.com
"""
import requests
from bs4 import BeautifulSoup
import time
import re

# Поисковые запросы
QUERIES = [
    'CSGO',
    'CS2',
    'CS:GO',
    'Counter-Strike',
    'КС2',
    'КСГО',
    'киберспорт',
]

def parse_search(query):
    """Парсим результаты поиска"""
    url = f'https://tgramsearch.com/search?query={query}'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
    }
    
    try:
        print(f"🔍 Ищу: {query}")
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            print(f"  ❌ Ошибка {response.status_code}")
            return []
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Ищем ссылки на группы/каналы
        groups = []
        
        # Ищем все ссылки на t.me
        links = soup.find_all('a', href=re.compile(r't\.me/'))
        
        for link in links:
            href = link.get('href', '')
            
            # Извлекаем username
            match = re.search(r't\.me/([a-zA-Z0-9_]+)', href)
            if match:
                username = match.group(1)
                
                # Пропускаем служебные
                if username in ['joinchat', 'addstickers', 'share']:
                    continue
                
                # Получаем название
                title = link.get_text(strip=True)
                if not title:
                    title = username
                
                groups.append({
                    'username': f'@{username}',
                    'title': title,
                    'url': href
                })
        
        print(f"  ✅ Найдено: {len(groups)}")
        return groups
        
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        return []


def main():
    print("""
╔══════════════════════════════════════════════════════════╗
║          ПАРСИНГ ГРУПП С TGRAMSEARCH.COM                ║
╚══════════════════════════════════════════════════════════╝
""")
    
    all_groups = {}
    
    for query in QUERIES:
        groups = parse_search(query)
        
        for group in groups:
            username = group['username']
            if username not in all_groups:
                all_groups[username] = group
        
        time.sleep(2)  # Задержка между запросами
    
    print("\n" + "="*60)
    print(f"📊 ВСЕГО УНИКАЛЬНЫХ: {len(all_groups)}")
    print("="*60 + "\n")
    
    if all_groups:
        print("📋 СПИСОК ДЛЯ promo_userbot.py:\n")
        print("TARGET_GROUPS = [")
        
        for username, group in all_groups.items():
            print(f"    '{username}',  # {group['title']}")
        
        print("]\n")
        
        # Сохраняем в файл
        with open('tgram_groups.txt', 'w', encoding='utf-8') as f:
            f.write("# Группы с tgramsearch.com\n\n")
            f.write("TARGET_GROUPS = [\n")
            for username, group in all_groups.items():
                f.write(f"    '{username}',  # {group['title']}\n")
            f.write("]\n")
        
        print("💾 Список сохранён в tgram_groups.txt")
    else:
        print("⚠️ Группы не найдены")


if __name__ == '__main__':
    main()
