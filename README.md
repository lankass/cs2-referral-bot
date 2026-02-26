# 🎮 CS2 Referral Bot

Telegram бот для получения бесплатных скинов CS2 через реферальную систему.

## 🚀 Быстрый старт

```bash
# Установка зависимостей
pip install -r requirements.txt

# Настройка
cp .env.example .env
# Отредактируй .env - добавь токены

# Запуск
python bot/main.py
```

## 📁 Структура проекта

```
cs2-referral-bot/
├── bot/                    # Основной код бота
│   ├── main.py            # Точка входа
│   ├── handlers.py        # Обработчики команд
│   ├── news_poster.py     # Автопостинг новостей
│   └── market_api.py      # API market.csgo.com
├── config/                # Конфигурация
│   └── settings.py        # Настройки
├── database/              # База данных
│   ├── db.py             # Работа с БД
│   ├── models.py         # Модели данных
│   └── bot.db            # SQLite база
├── docs/                  # Документация
├── tests/                 # Тесты
├── scripts/              # Утилиты
├── logs/                 # Логи
└── .env                  # Переменные окружения
```

## 📚 Документация

- **[🚀 Быстрый старт](docs/QUICK_START.md)** - Начни отсюда!
- **[☁️ Деплой на Timeweb Cloud](TIMEWEB_QUICKSTART.md)** - Запуск на сервере за 5 минут!
- **[🏗️ Архитектура](docs/ARCHITECTURE.md)** - Структура проекта
- [Быстрый деплой](docs/БЫСТРЫЙ_ДЕПЛОЙ.md)
- [Инструкция по использованию](docs/ИНСТРУКЦИЯ_ПО_ИСПОЛЬЗОВАНИЮ.md)
- [Деплой на Railway](docs/DEPLOY_RAILWAY.md)
- [Деплой на Timeweb (полная версия)](docs/DEPLOY_TIMEWEB.md)
- [Настройка GitHub](docs/GITHUB_SETUP.md)
- [Монетизация](docs/MONETIZATION.md)

## ⚙️ Основные функции

- ✅ Автоматическая реферальная система
- ✅ Автопостинг новостей CS2 каждый час
- ✅ Интеграция с **LIS-SKINS API** для автоматической покупки скинов
- ✅ Случайная цена скина от 5 до 10 рублей
- ✅ Автоматическая отправка трейдов
- ✅ Кнопочный интерфейс
- ✅ Отслеживание рефералов через invite links
- ✅ База данных SQLite

## 🔧 Требования

- Python 3.9+
- Telegram Bot Token
- LIS-SKINS API Key (получить на [lis-skins.com](https://lis-skins.com))

## 📝 Лицензия

MIT

## 👨‍💻 Автор

@LankaStar
