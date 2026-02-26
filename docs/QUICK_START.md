# 🚀 Быстрый старт

## 1. Установка зависимостей

```bash
cd cs2-referral-bot
pip install -r requirements.txt
```

## 2. Настройка

Скопируй `.env.example` в `.env` и заполни:

```bash
cp .env.example .env
nano .env
```

Нужные переменные:
- `BOT_TOKEN` - Токен от @BotFather
- `CHANNEL_ID` - ID канала (получи через scripts/get_channel_id.py)
- `CHANNEL_USERNAME` - Username канала без @
- `MARKET_API_KEY` - API ключ с market.csgo.com
- `REFERRALS_REQUIRED` - Сколько рефералов нужно (по умолчанию 5)

## 3. Запуск

### Обычный запуск (для теста)
```bash
python3 bot/main.py
```

### В фоне (для продакшена)
```bash
nohup python3 bot/main.py > logs/bot.log 2>&1 &
```

### Остановка
```bash
# Найти процесс
ps aux | grep "bot/main.py"

# Убить процесс
kill <PID>
```

## 4. Проверка

### Тесты
```bash
# Тест промо-поста
python3 tests/test_promo.py

# Тест новости с картинкой
python3 tests/test_post_with_image.py
```

### Логи
```bash
# Смотреть логи в реальном времени
tail -f logs/bot.log

# Последние 50 строк
tail -50 logs/bot.log
```

## 5. Настройка канала

1. Создай приватный канал в Telegram
2. Добавь бота как администратора
3. Включи "Запросы на вступление" в настройках канала
4. Получи ID канала через `scripts/get_channel_id.py`

## 6. Деплой на сервер

См. документацию:
- [Railway](DEPLOY_RAILWAY.md)
- [Общий деплой](DEPLOY.md)

## 🔧 Полезные команды

```bash
# Структура проекта
find . -maxdepth 2 -not -path '*/\.*'

# Очистить логи
> logs/bot.log

# Проверить процессы
ps aux | grep python

# Убить все процессы бота
pkill -f "bot/main.py"
```

## 📚 Дополнительно

- [Архитектура проекта](ARCHITECTURE.md)
- [Инструкция по использованию](ИНСТРУКЦИЯ_ПО_ИСПОЛЬЗОВАНИЮ.md)
- [Монетизация](MONETIZATION.md)
