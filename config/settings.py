import os
from dotenv import load_dotenv

load_dotenv()

# Telegram
BOT_TOKEN = os.getenv('BOT_TOKEN')
CHANNEL_ID = os.getenv('CHANNEL_ID', '-1002345678901')  # Числовой ID для приватного канала
CHANNEL_USERNAME = os.getenv('CHANNEL_USERNAME', 'LankaCS2')
CHANNEL_INVITE_LINK = os.getenv('CHANNEL_INVITE_LINK', 'https://t.me/+d7wZipoWx9BjY2Yy')

# Market API (market.csgo.com)
MARKET_API_KEY = os.getenv('MARKET_API_KEY')
MARKET_BASE_URL = os.getenv('MARKET_BASE_URL', 'https://market.csgo.com/api')

# LIS-Skins API
LIS_SKINS_API_KEY = os.getenv('LIS_SKINS_API_KEY')
LIS_SKINS_BASE_URL = os.getenv('LIS_SKINS_BASE_URL', 'https://api.lis-skins.com/v1')

# Bot Settings
ADMIN_USER_ID = int(os.getenv('ADMIN_USER_ID', 733295336))
MIN_SKIN_PRICE_RUB = int(os.getenv('MIN_SKIN_PRICE_RUB', 500))  # 5 рублей = 500 копеек
MAX_SKIN_PRICE_RUB = int(os.getenv('MAX_SKIN_PRICE_RUB', 1000))  # 10 рублей = 1000 копеек
REFERRALS_REQUIRED = int(os.getenv('REFERRALS_REQUIRED', 5))
NEWS_POST_INTERVAL_MINUTES = int(os.getenv('NEWS_POST_INTERVAL_MINUTES', 180))  # 3 часа между постами

# Database
DATABASE_PATH = os.getenv('DATABASE_PATH', 'database/bot.db')

# Validation
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не установлен в .env файле")
if not MARKET_API_KEY and not LIS_SKINS_API_KEY:
    raise ValueError("Необходим хотя бы один API ключ: MARKET_API_KEY или LIS_SKINS_API_KEY")
