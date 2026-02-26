"""
Миграция: добавляем поле skins_claimed вместо skin_received
"""
import asyncio
import aiosqlite
from config.settings import DATABASE_PATH

async def migrate():
    async with aiosqlite.connect(DATABASE_PATH) as db:
        # Проверяем есть ли уже колонка skins_claimed
        async with db.execute("PRAGMA table_info(users)") as cursor:
            columns = await cursor.fetchall()
            column_names = [col[1] for col in columns]
            
            if 'skins_claimed' not in column_names:
                print("Добавляем колонку skins_claimed...")
                # Добавляем новую колонку
                await db.execute('ALTER TABLE users ADD COLUMN skins_claimed INTEGER DEFAULT 0')
                
                # Копируем данные из skin_received в skins_claimed
                await db.execute('UPDATE users SET skins_claimed = skin_received')
                
                await db.commit()
                print("✅ Миграция завершена!")
            else:
                print("✅ Колонка skins_claimed уже существует")

if __name__ == '__main__':
    asyncio.run(migrate())
