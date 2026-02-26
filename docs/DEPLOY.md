# Инструкция по деплою на Railway

## Шаг 1: Подготовка

1. Зарегистрируйся на [Railway.app](https://railway.app)
2. Подключи свой GitHub аккаунт
3. Создай репозиторий на GitHub и загрузи туда этот проект

## Шаг 2: Создание проекта на Railway

1. Нажми "New Project"
2. Выбери "Deploy from GitHub repo"
3. Выбери свой репозиторий с ботом
4. Railway автоматически определит Python проект

## Шаг 3: Настройка переменных окружения

В разделе "Variables" добавь:

```
BOT_TOKEN=8592101404:AAGgqR2p1Ml8eYIwzJENzYaoCOUt1KYdbNg
CHANNEL_ID=@LankaCS2
CHANNEL_USERNAME=LankaCS2
MARKET_API_KEY=r9Py7m1a6YFyZB8Kmsxp3KIe1EmL4J
MARKET_BASE_URL=https://market.csgo.com/api
MAX_SKIN_PRICE_RUB=1000
REFERRALS_REQUIRED=5
NEWS_POST_INTERVAL_HOURS=3
DATABASE_PATH=database/bot.db
```

## Шаг 4: Деплой

1. Railway автоматически задеплоит бота
2. Проверь логи в разделе "Deployments"
3. Бот должен запуститься и отправить сообщение в канал

## Шаг 5: Настройка канала

1. Добавь бота в канал @LankaCS2 как администратора
2. Дай права на публикацию сообщений
3. Проверь что бот может постить

## Мониторинг

- Railway показывает использование ресурсов
- Бесплатный план: 500 часов/месяц
- Бот потребляет минимум ресурсов, должно хватить

## Альтернативные варианты хостинга

### Render.com
1. Создай аккаунт на render.com
2. New → Web Service
3. Подключи GitHub репозиторий
4. Build Command: `pip install -r requirements.txt`
5. Start Command: `python bot/main.py`

### PythonAnywhere
1. Создай аккаунт на pythonanywhere.com
2. Upload файлы через Files
3. Создай виртуальное окружение
4. Запусти через консоль

## Проблемы и решения

### Бот не запускается
- Проверь переменные окружения
- Проверь логи Railway
- Убедись что токен бота правильный

### Бот не постит в канал
- Добавь бота в канал как админа
- Проверь CHANNEL_ID (должен быть @username или -100...)
- Дай права на публикацию

### Нет денег на балансе market.csgo.com
- Пополни баланс на сайте
- Минимум 50-100 рублей для начала
