"""
Скрипт для получения ID приватного канала
"""
import asyncio
from telegram import Bot
from config.settings import BOT_TOKEN

async def get_channel_id():
    bot = Bot(token=BOT_TOKEN)
    
    # Получаем обновления
    updates = await bot.get_updates()
    
    print("Последние обновления:")
    for update in updates[-5:]:
        print(f"Update ID: {update.update_id}")
        if update.message:
            print(f"  Chat ID: {update.message.chat.id}")
            print(f"  Chat Title: {update.message.chat.title}")
        if update.channel_post:
            print(f"  Channel ID: {update.channel_post.chat.id}")
            print(f"  Channel Title: {update.channel_post.chat.title}")
    
    print("\n" + "="*50)
    print("Отправь любое сообщение в канал, затем запусти скрипт снова")
    print("="*50)

if __name__ == '__main__':
    asyncio.run(get_channel_id())
