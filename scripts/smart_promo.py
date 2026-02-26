#!/usr/bin/env python3
"""
Умная рассылка промо с аналитикой (Telethon)
"""

from telethon import TelegramClient
import asyncio
import random
import json
from datetime import datetime, timedelta

# Настройки
API_ID = 0
API_HASH = ""
SESSION_NAME = "promo_session"
STATS_FILE = "promo_stats.json"

# Чаты для промо
TARGET_CHATS = [
    # Добавь свои чаты
]

# Промо-тексты с весами
PROMO_TEXTS = {
    "short": {
        "text": """🎁 ХАЛЯВА! Бесплатные скины CS2!

Зови 5 друзей → получай скин до 10₽
Все автоматом, без развода 🔥

Бот: @LankaSkins_bot
Канал: @LankaCS2""",
        "weight": 1.0,
        "success": 0,
        "total": 0
    },
    "medium": {
        "text": """💎 СКИНЫ CS2 НАХАЛЯВУ!

Короче, схема простая:
• Заходишь в бота @LankaSkins_bot
• Зовешь 5 друзей в канал
• Получаешь скин на 5-10 рублей
• Профит! 🎯

Без обмана, все автоматом ✅
Канал: @LankaCS2""",
        "weight": 1.0,
        "success": 0,
        "total": 0
    },
    "casual": {
        "text": """Кстати, нашел бот где можно нафармить скин за рефералов 👀

@LankaSkins_bot - зовешь 5 челов, получаешь скин

Сам проверил, работает 🔥
Канал: @LankaCS2""",
        "weight": 1.0,
        "success": 0,
        "total": 0
    },
    "aggressive": {
        "text": """💰 СКИНЫ ЗА ВОЗДУХ?!

Да, это реально работает 🤯

Что нужно:
→ 5 друзей
→ 2 минуты времени
→ Скин у тебя в кармане! 🎯

Бот: @LankaSkins_bot
Канал: @LankaCS2""",
        "weight": 1.0,
        "success": 0,
        "total": 0
    }
}

def load_stats():
    """Загрузить статистику"""
    try:
        with open(STATS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {
            'chats': {},
            'texts': PROMO_TEXTS.copy(),
            'total_sent': 0,
            'total_success': 0,
            'total_failed': 0
        }

def save_stats(stats):
    """Сохранить статистику"""
    with open(STATS_FILE, 'w', encoding='utf-8') as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)

def choose_text(stats):
    """Выбрать текст на основе статистики"""
    texts = stats['texts']
    
    weights = []
    text_keys = []
    
    for key, data in texts.items():
        if data['total'] > 0:
            success_rate = data['success'] / data['total']
            weight = data['weight'] * (1 + success_rate)
        else:
            weight = data['weight']
        
        weights.append(weight)
        text_keys.append(key)
    
    chosen_key = random.choices(text_keys, weights=weights)[0]
    return chosen_key, texts[chosen_key]['text']

def can_send_to_chat(chat_id, stats):
    """Проверить можно ли отправлять в чат"""
    chat_stats = stats['chats'].get(str(chat_id), {})
    
    if chat_stats.get('banned', False):
        return False, "Забанен"
    
    last_sent = chat_stats.get('last_sent')
    if last_sent:
        last_date = datetime.fromisoformat(last_sent)
        if datetime.now() - last_date < timedelta(days=7):
            return False, "Слишком рано"
    
    return True, "OK"

async def smart_send():
    """Умная рассылка"""
    
    if API_ID == 0 or not API_HASH:
        print("❌ Настрой API_ID и API_HASH!")
        return
    
    if not TARGET_CHATS:
        print("❌ Список чатов пуст!")
        return
    
    stats = load_stats()
    
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    
    await client.start()
    
    me = await client.get_me()
    print(f"✅ Авторизован как: {me.first_name}")
    print(f"📊 Статистика: {stats['total_sent']} отправлено, {stats['total_success']} успешно\n")
    print(f"📢 Начинаю умную рассылку в {len(TARGET_CHATS)} чатов...\n")
    
    for chat in TARGET_CHATS:
        chat_id = str(chat)
        
        can_send, reason = can_send_to_chat(chat, stats)
        
        if not can_send:
            print(f"⏭️  Пропускаю {chat}: {reason}")
            continue
        
        try:
            text_key, promo_text = choose_text(stats)
            
            print(f"📤 Отправляю в {chat} (текст: {text_key})...", end=" ")
            
            await client.send_message(
                entity=chat,
                message=promo_text
            )
            
            print("✅ Успешно!")
            
            # Обновляем статистику
            if chat_id not in stats['chats']:
                stats['chats'][chat_id] = {}
            
            stats['chats'][chat_id]['last_sent'] = datetime.now().isoformat()
            stats['chats'][chat_id]['sent_count'] = stats['chats'][chat_id].get('sent_count', 0) + 1
            
            stats['texts'][text_key]['success'] += 1
            stats['texts'][text_key]['total'] += 1
            
            stats['total_sent'] += 1
            stats['total_success'] += 1
            
            save_stats(stats)
            
            delay = random.randint(30, 60)
            print(f"⏳ Жду {delay} секунд...\n")
            await asyncio.sleep(delay)
            
        except Exception as e:
            error_msg = str(e).lower()
            
            print(f"❌ Ошибка: {e}\n")
            
            stats['texts'][text_key]['total'] += 1
            stats['total_sent'] += 1
            stats['total_failed'] += 1
            
            if 'banned' in error_msg or 'forbidden' in error_msg:
                if chat_id not in stats['chats']:
                    stats['chats'][chat_id] = {}
                stats['chats'][chat_id]['banned'] = True
                print(f"🚫 Чат {chat} добавлен в черный список")
            
            save_stats(stats)
    
    print(f"\n📊 Финальная статистика:")
    print(f"✅ Успешно: {stats['total_success']}")
    print(f"❌ Ошибок: {stats['total_failed']}")
    print(f"\n📈 Эффективность текстов:")
    
    for key, data in stats['texts'].items():
        if data['total'] > 0:
            rate = (data['success'] / data['total']) * 100
            print(f"  {key}: {rate:.1f}% ({data['success']}/{data['total']})")
    
    await client.disconnect()

async def show_stats():
    """Показать статистику"""
    stats = load_stats()
    
    print("═══════════════════════════════════════")
    print("📊 СТАТИСТИКА ПРОМО")
    print("═══════════════════════════════════════\n")
    
    print(f"📤 Всего отправлено: {stats['total_sent']}")
    print(f"✅ Успешно: {stats['total_success']}")
    print(f"❌ Ошибок: {stats['total_failed']}")
    
    if stats['total_sent'] > 0:
        success_rate = (stats['total_success'] / stats['total_sent']) * 100
        print(f"📈 Успешность: {success_rate:.1f}%")
    
    print(f"\n📝 Эффективность текстов:")
    for key, data in stats['texts'].items():
        if data['total'] > 0:
            rate = (data['success'] / data['total']) * 100
            print(f"  • {key}: {rate:.1f}% ({data['success']}/{data['total']})")
    
    print(f"\n💬 Чаты ({len(stats['chats'])}):")
    for chat_id, data in stats['chats'].items():
        status = "🚫 Забанен" if data.get('banned') else "✅ Активен"
        sent = data.get('sent_count', 0)
        last = data.get('last_sent', 'Никогда')
        if last != 'Никогда':
            last = datetime.fromisoformat(last).strftime('%d.%m.%Y %H:%M')
        print(f"  • {chat_id}: {status}, отправлено: {sent}, последний: {last}")

if __name__ == '__main__':
    print("═══════════════════════════════════════")
    print("🧠 УМНАЯ РАССЫЛКА ПРОМО (Telethon)")
    print("═══════════════════════════════════════\n")
    
    print("Выбери режим:")
    print("1. Умная рассылка")
    print("2. Показать статистику")
    print("3. Сбросить статистику")
    print("4. Выход\n")
    
    choice = input("Твой выбор (1-4): ")
    
    if choice == "1":
        print("\n🧠 Запускаю умную рассылку...\n")
        asyncio.run(smart_send())
    elif choice == "2":
        asyncio.run(show_stats())
    elif choice == "3":
        confirm = input("Точно сбросить? (yes/no): ")
        if confirm.lower() == "yes":
            save_stats({
                'chats': {},
                'texts': PROMO_TEXTS.copy(),
                'total_sent': 0,
                'total_success': 0,
                'total_failed': 0
            })
            print("✅ Статистика сброшена")
    else:
        print("👋 Пока!")
