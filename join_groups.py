#!/usr/bin/env python3
"""Автоматическое вступление в группы из found_groups.json"""
import asyncio
import json
from telethon import TelegramClient
from telethon.errors import FloodWaitError, ChannelPrivateError, InviteHashExpiredError
import logging
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

API_ID = int(os.getenv('USERBOT_API_ID', '32422733'))
API_HASH = os.getenv('USERBOT_API_HASH', '2bf5f1ca6e469c98e4f7d0df0470fe78')
SESSION_FILE = 'userbot_session'

async def join_groups():
    """Вступить во все группы"""
    client = TelegramClient(SESSION_FILE, API_ID, API_HASH)
    
    try:
        await client.connect()
        
        if not await client.is_user_authorized():
            logger.error("❌ Сессия не авторизована!")
            return
        
        me = await client.get_me()
        logger.info(f"✅ Аккаунт: {me.first_name} (ID: {me.id})")
        
        # Загружаем группы
        with open('found_groups.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            groups = data.get('groups', [])
        
        # Фильтруем (минимум 50 участников, исключаем 'other')
        filtered_groups = [
            g for g in groups
            if g.get('members', 0) >= 50
            and g.get('category') not in ['other']
        ]
        
        logger.info(f"📊 Групп для вступления: {len(filtered_groups)}")
        print(f"\n{'='*60}")
        print(f"🚀 НАЧИНАЕМ ВСТУПЛЕНИЕ В ГРУППЫ")
        print(f"{'='*60}\n")
        
        joined = 0
        already_member = 0
        failed = 0
        
        for idx, group in enumerate(filtered_groups, 1):
            group_id = group.get('username') or group.get('id')
            group_name = group.get('name', 'Unknown')
            members = group.get('members', 0)
            
            try:
                logger.info(f"[{idx}/{len(filtered_groups)}] {group_id}")
                logger.info(f"   📝 {group_name} ({members:,} чел.)")
                
                # Пробуем вступить
                if isinstance(group_id, str) and group_id.startswith('@'):
                    entity = await client.get_entity(group_id)
                else:
                    entity = await client.get_entity(int(group_id))
                
                # Проверяем уже участник или нет
                try:
                    participant = await client.get_permissions(entity, me)
                    if participant:
                        logger.info(f"   ✅ Уже участник")
                        already_member += 1
                        continue
                except:
                    pass
                
                # Вступаем
                await client(JoinChannelRequest(entity))
                logger.info(f"   ✅ ВСТУПИЛ!")
                joined += 1
                
                # Задержка между вступлениями
                await asyncio.sleep(2)
                
            except FloodWaitError as e:
                wait_time = e.seconds
                logger.warning(f"   ⚠️  FloodWait: {wait_time} сек")
                await asyncio.sleep(wait_time + 5)
            
            except ChannelPrivateError:
                logger.error(f"   ❌ Приватная группа (нужна ссылка-приглашение)")
                failed += 1
            
            except InviteHashExpiredError:
                logger.error(f"   ❌ Ссылка устарела")
                failed += 1
            
            except Exception as e:
                logger.error(f"   ❌ Ошибка: {e}")
                failed += 1
        
        # Итоги
        print(f"\n{'='*60}")
        print(f"🏁 ЗАВЕРШЕНО")
        print(f"{'='*60}")
        print(f"✅ Вступил: {joined}")
        print(f"👥 Уже участник: {already_member}")
        print(f"❌ Не удалось: {failed}")
        print(f"📊 Всего: {len(filtered_groups)}")
        print(f"{'='*60}\n")
        
        if joined > 0 or already_member > 0:
            print("🎯 Теперь можно запустить рассылку:")
            print("   python3 mass_promo_userbot.py")
        
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
    finally:
        await client.disconnect()

if __name__ == '__main__':
    # Импортируем JoinChannelRequest
    from telethon.tl.functions.channels import JoinChannelRequest
    
    print(f"""
╔══════════════════════════════════════════════════════════╗
║          АВТОМАТИЧЕСКОЕ ВСТУПЛЕНИЕ В ГРУППЫ             ║
╚══════════════════════════════════════════════════════════╝

⚠️  ВНИМАНИЕ:
- Telegram может ограничить вступления (FloodWait)
- Скрипт автоматически подождет нужное время
- Не прерывай процесс!

🚀 Запуск...
""")
    
    asyncio.run(join_groups())
