"""
Скрипт для тестирования бота локально
"""
import asyncio
from bot.market_api import MarketAPI
from database.db import Database
from config.settings import BOT_TOKEN

async def test_market_api():
    """Тест API market.csgo.com"""
    print("🔍 Тестирование Market API...")
    market = MarketAPI()
    
    # Получаем баланс
    balance = await market.get_balance()
    if balance is not None:
        print(f"✅ Баланс: {balance} RUB")
    else:
        print("❌ Ошибка получения баланса")
    
    # Получаем дешевые скины
    skins = await market.get_cheap_skins(limit=5)
    if skins:
        print(f"✅ Найдено {len(skins)} дешевых скинов:")
        for skin in skins:
            print(f"  - {skin['name']}: {skin['price']} RUB")
    else:
        print("❌ Не найдено дешевых скинов")
    
    # Тест парсинга Trade URL
    test_url = "https://steamcommunity.com/tradeoffer/new/?partner=123456&token=AbCdEfGh"
    parsed = market.parse_trade_url(test_url)
    if parsed:
        print(f"✅ Trade URL распарсен: partner={parsed['partner']}, token={parsed['token']}")
    else:
        print("❌ Ошибка парсинга Trade URL")

async def test_database():
    """Тест базы данных"""
    print("\n🔍 Тестирование базы данных...")
    db = Database()
    
    # Инициализация
    await db.init_db()
    print("✅ База данных инициализирована")
    
    # Добавление тестового пользователя
    test_user_id = 123456789
    await db.add_user(test_user_id, "testuser", "Test User")
    print("✅ Тестовый пользователь добавлен")
    
    # Получение пользователя
    user = await db.get_user(test_user_id)
    if user:
        print(f"✅ Пользователь найден: {user['first_name']}")
    else:
        print("❌ Пользователь не найден")
    
    # Статистика
    stats = await db.get_stats()
    print(f"✅ Статистика: {stats}")

async def test_bot_token():
    """Тест токена бота"""
    print("\n🔍 Тестирование токена бота...")
    from telegram import Bot
    
    try:
        bot = Bot(token=BOT_TOKEN)
        me = await bot.get_me()
        print(f"✅ Бот подключен: @{me.username}")
    except Exception as e:
        print(f"❌ Ошибка подключения бота: {e}")

async def main():
    """Запуск всех тестов"""
    print("🚀 Запуск тестов...\n")
    
    await test_bot_token()
    await test_database()
    await test_market_api()
    
    print("\n✅ Все тесты завершены!")

if __name__ == '__main__':
    asyncio.run(main())
