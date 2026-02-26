# 🏗️ Архитектура проекта

## 📁 Структура директорий

```
cs2-referral-bot/
│
├── 📂 bot/                      # Основной код бота
│   ├── __init__.py
│   ├── main.py                  # Точка входа, запуск бота
│   ├── handlers.py              # Обработчики команд и кнопок
│   ├── news_poster.py           # Автопостинг новостей в канал
│   └── market_api.py            # Интеграция с market.csgo.com
│
├── 📂 config/                   # Конфигурация
│   ├── __init__.py
│   └── settings.py              # Настройки из .env
│
├── 📂 database/                 # База данных
│   ├── __init__.py
│   ├── db.py                    # Работа с БД (CRUD операции)
│   ├── models.py                # Модели данных
│   └── bot.db                   # SQLite база (не в git)
│
├── 📂 docs/                     # Документация
│   ├── ARCHITECTURE.md          # Этот файл
│   ├── БЫСТРЫЙ_ДЕПЛОЙ.md       # Гайд по деплою
│   ├── ИНСТРУКЦИЯ_ПО_ИСПОЛЬЗОВАНИЮ.md
│   ├── DEPLOY_RAILWAY.md
│   ├── GITHUB_SETUP.md
│   ├── MONETIZATION.md
│   └── ...
│
├── 📂 tests/                    # Тесты
│   ├── __init__.py
│   ├── test_bot.py              # Тест основного функционала
│   ├── test_post.py             # Тест постинга новостей
│   ├── test_post_with_image.py  # Тест с картинками
│   └── test_promo.py            # Тест промо-постов
│
├── 📂 scripts/                  # Утилиты
│   ├── __init__.py
│   ├── get_channel_id.py        # Получить ID канала
│   └── README.md
│
├── 📂 logs/                     # Логи (не в git)
│   ├── bot.log                  # Основной лог
│   └── README.md
│
├── 📄 .env                      # Переменные окружения (не в git)
├── 📄 .env.example              # Пример .env
├── 📄 .gitignore                # Игнорируемые файлы
├── 📄 requirements.txt          # Python зависимости
├── 📄 runtime.txt               # Версия Python
├── 📄 Procfile                  # Для деплоя на Heroku/Railway
├── 📄 railway.json              # Конфиг Railway
├── 📄 nixpacks.toml             # Конфиг Nixpacks
└── 📄 README.md                 # Главный README
```

## 🔄 Поток данных

### 1. Запуск бота
```
main.py → загружает settings.py → инициализирует Database → запускает handlers
```

### 2. Обработка команд
```
Пользователь → /start → handlers.py → db.py → ответ пользователю
```

### 3. Реферальная система
```
Пользователь → /referral → создается invite link → 
→ Друг переходит → handle_chat_join_request → db.add_referral() → 
→ Уведомление реферера
```

### 4. Автопостинг новостей
```
Каждый час → post_news_job() → news_poster.get_random_news() → 
→ Парсинг RSS → Форматирование → Отправка в канал
```

## 🗄️ База данных

### Таблицы:

1. **users** - Пользователи бота
   - user_id (PK)
   - username
   - first_name
   - referrer_id (FK)
   - trade_url
   - skin_received
   - created_at

2. **referrals** - Рефералы
   - id (PK)
   - referrer_id (FK)
   - referred_id (FK)
   - created_at

3. **skin_transactions** - История выдачи скинов
   - id (PK)
   - user_id (FK)
   - skin_name
   - price_kopeks
   - created_at

4. **posted_news** - Опубликованные новости (для дедупликации)
   - id (PK)
   - news_url (UNIQUE)
   - title
   - posted_at

## 🔌 Внешние API

### Telegram Bot API
- Получение обновлений (polling)
- Отправка сообщений
- Создание invite links
- Одобрение join requests

### Market.csgo.com API
- Получение списка скинов
- Покупка скинов (в разработке)

### RSS Feeds
- Playground.ru
- StopGame.ru
- DTF
- Cybersport.ru
- Игромания

## 🎯 Основные компоненты

### bot/main.py
- Инициализация Application
- Регистрация handlers
- Запуск polling
- Планирование задач (автопостинг)

### bot/handlers.py
- Обработчики команд (/start, /profile, /referral, etc.)
- Обработчики кнопок (callback_query)
- Обработчики join requests
- Валидация данных

### bot/news_poster.py
- Парсинг RSS лент
- Фильтрация новостей (CS2, интересные)
- Форматирование постов
- Создание промо-постов
- Дедупликация новостей

### database/db.py
- CRUD операции для всех таблиц
- Подсчет рефералов
- Проверка дубликатов новостей
- Очистка старых записей

## 🚀 Деплой

### Локально
```bash
python bot/main.py
```

### В фоне (Mac/Linux)
```bash
nohup python bot/main.py > logs/bot.log 2>&1 &
```

### Railway
```bash
railway up
```

## 🔧 Конфигурация

Все настройки в `.env`:
- `BOT_TOKEN` - Токен Telegram бота
- `CHANNEL_ID` - ID канала для постов
- `CHANNEL_USERNAME` - Username канала
- `MARKET_API_KEY` - API ключ market.csgo.com
- `REFERRALS_REQUIRED` - Сколько рефералов нужно
- `NEWS_POST_INTERVAL_HOURS` - Интервал постинга (часы)

## 📊 Мониторинг

Логи пишутся в:
- `logs/bot.log` - Файл
- stdout - Консоль

Уровень логирования: INFO

## 🔐 Безопасность

- `.env` не в git
- `bot.db` не в git
- Логи не в git
- API ключи только в переменных окружения
- Валидация всех пользовательских данных

## 🎨 Стиль кода

- Python 3.9+
- Async/await для всех IO операций
- Type hints где возможно
- Docstrings для функций
- Живой, разговорный язык в сообщениях
