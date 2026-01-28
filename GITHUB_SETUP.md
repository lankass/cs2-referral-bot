# Загрузка проекта на GitHub

## Шаг 1: Создай репозиторий на GitHub

1. Открой [github.com](https://github.com)
2. Нажми "New repository"
3. Название: `cs2-referral-bot`
4. Описание: `Telegram bot for CS2 skins referral program`
5. Выбери: **Private** (чтобы никто не видел твой код)
6. НЕ добавляй README, .gitignore, license
7. Нажми "Create repository"

## Шаг 2: Загрузи код

### Вариант 1: Через терминал (рекомендуется)

```bash
cd cs2-referral-bot

# Инициализируй git
git init

# Добавь все файлы (кроме .env - он в .gitignore)
git add .

# Сделай первый коммит
git commit -m "Initial commit: CS2 Referral Bot"

# Подключи GitHub репозиторий (замени USERNAME на свой)
git remote add origin https://github.com/USERNAME/cs2-referral-bot.git

# Загрузи код
git branch -M main
git push -u origin main
```

### Вариант 2: Через GitHub Desktop

1. Скачай [GitHub Desktop](https://desktop.github.com)
2. File → Add Local Repository
3. Выбери папку `cs2-referral-bot`
4. Нажми "Publish repository"
5. Выбери Private
6. Готово!

## Шаг 3: Проверь что загрузилось

Открой свой репозиторий на GitHub и проверь:

✅ Должны быть:
- bot/
- config/
- database/
- .env.example
- .gitignore
- requirements.txt
- README.md
- и все остальные файлы

❌ НЕ должно быть:
- .env (с секретными данными!)
- *.db (база данных)
- __pycache__/

## Шаг 4: Настрой для Railway

Теперь можешь подключить репозиторий к Railway:

1. Открой [railway.app](https://railway.app)
2. New Project → Deploy from GitHub
3. Выбери репозиторий `cs2-referral-bot`
4. Добавь переменные окружения (из .env файла)
5. Деплой!

## ⚠️ ВАЖНО: Безопасность

### НЕ загружай на GitHub:

- ❌ `.env` файл (токены, ключи)
- ❌ `*.db` файлы (база данных)
- ❌ Логи с личными данными

### Если случайно загрузил .env:

1. **Немедленно** смени все токены и ключи:
   - Создай новый токен бота через @BotFather
   - Создай новый API ключ на market.csgo.com

2. Удали .env из репозитория:
```bash
git rm --cached .env
git commit -m "Remove .env"
git push
```

3. Сделай репозиторий Private

## Обновление кода

Когда вносишь изменения:

```bash
# Добавь изменения
git add .

# Сделай коммит
git commit -m "Описание изменений"

# Загрузи на GitHub
git push
```

Railway автоматически задеплоит новую версию!

## Полезные команды Git

```bash
# Проверить статус
git status

# Посмотреть историю
git log

# Отменить изменения
git checkout -- filename

# Создать ветку
git checkout -b feature-name

# Переключиться на main
git checkout main
```

## Готово! 🎉

Теперь твой код на GitHub и готов к деплою на Railway!

Следующий шаг: [DEPLOY.md](DEPLOY.md)
