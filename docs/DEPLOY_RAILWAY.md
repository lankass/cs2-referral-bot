# 🚀 Деплой бота на Railway.app

## Шаг 1: Создай аккаунт на Railway

1. Перейди на https://railway.app
2. Нажми "Login" → "Login with GitHub"
3. Авторизуйся через GitHub

## Шаг 2: Создай новый проект

1. Нажми "New Project"
2. Выбери "Deploy from GitHub repo"
3. Если репозитория нет - выбери "Empty Project"

## Шаг 3: Загрузи код

### Вариант А: Через GitHub (рекомендуется)

1. Создай репозиторий на GitHub
2. Загрузи туда папку `cs2-referral-bot`
3. В Railway выбери этот репозиторий

### Вариант Б: Через Railway CLI

```bash
# Установи Railway CLI
npm i -g @railway/cli

# Войди в аккаунт
railway login

# Инициализируй проект
cd cs2-referral-bot
railway init

# Задеплой
railway up
```

## Шаг 4: Настрой переменные окружения

В Railway перейди в Settings → Variables и добавь:

```
BOT_TOKEN=8592101404:AAGgqR2p1Ml8eYIwzJENzYaoCOUt1KYdbNg
CHANNEL_ID=-1003739646266
CHANNEL_USERNAME=LankaCS2
CHANNEL_INVITE_LINK=https://t.me/+d7wZipoWx9BjY2Yy
MARKET_API_KEY=r9Py7m1a6YFyZB8Kmsxp3KIe1EmL4J4
MARKET_BASE_URL=https://market.csgo.com/api
MIN_SKIN_PRICE_RUB=500
MAX_SKIN_PRICE_RUB=1000
REFERRALS_REQUIRED=5
NEWS_POST_INTERVAL_HOURS=1
DATABASE_PATH=database/bot.db
```

## Шаг 5: Запусти бота

1. Railway автоматически задеплоит бота
2. Проверь логи в разделе "Deployments"
3. Бот должен запуститься и работать 24/7!

## ✅ Готово!

Теперь бот работает на сервере Railway и будет работать даже когда твой компьютер выключен.

## 📊 Мониторинг

- Логи: Railway → Deployments → View Logs
- Перезапуск: Railway → Settings → Restart
- Статистика: Railway → Metrics

## 💰 Лимиты бесплатного плана

- 500 часов в месяц (примерно 20 дней)
- Если нужно больше - можно добавить $5 на аккаунт

## 🔧 Обновление бота

Если изменил код:
1. Закоммить изменения в GitHub
2. Railway автоматически задеплоит новую версию

Или через CLI:
```bash
railway up
```
