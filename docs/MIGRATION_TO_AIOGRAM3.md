# 🔄 Миграция на aiogram 3

Бот успешно переписан с `python-telegram-bot` на `aiogram 3`!

## ✅ Что изменилось

### Библиотека
- **Было**: python-telegram-bot 20.x
- **Стало**: aiogram 3.4.1

### Преимущества aiogram 3:
- 🚀 Быстрее и легче
- 💪 Более современный API
- 🎯 Лучше документация
- ⚡️ Меньше зависимостей
- 🔥 Активное комьюнити

## 📦 Установка

```bash
# Удали старые зависимости
pip3 uninstall python-telegram-bot

# Установи новые
pip3 install -r requirements.txt
```

## 🔧 Основные изменения в коде

### 1. Импорты

**Было:**
```python
from telegram import Update, InlineKeyboardButton
from telegram.ext import Application, CommandHandler
from telegram.constants import ParseMode
```

**Стало:**
```python
from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.filters import Command, CommandStart
from aiogram.enums import ParseMode
```

### 2. Обработчики

**Было:**
```python
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет!")
```

**Стало:**
```python
@router.message(CommandStart())
async def start(message: Message):
    await message.answer("Привет!")
```

### 3. Кнопки

**Было:**
```python
keyboard = [[InlineKeyboardButton("Текст", callback_data='data')]]
reply_markup = InlineKeyboardMarkup(keyboard)
```

**Стало:**
```python
keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Текст", callback_data='data')]
])
```

### 4. Callback Query

**Было:**
```python
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("Текст")
```

**Стало:**
```python
@router.callback_query(F.data == 'button')
async def button_handler(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text("Текст")
```

### 5. Запуск бота

**Было:**
```python
application = Application.builder().token(BOT_TOKEN).build()
application.add_handler(CommandHandler("start", start))
application.run_polling()
```

**Стало:**
```python
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
dp.include_router(router)
await dp.start_polling(bot)
```

## 🎯 Что работает

- ✅ Все команды (/start, /profile, /referral, etc.)
- ✅ Кнопочный интерфейс
- ✅ Обработка join requests
- ✅ Автопостинг новостей
- ✅ База данных
- ✅ Реферальная система

## 🚀 Запуск

```bash
# Обычный запуск
python3 bot/main.py

# В фоне
nohup python3 bot/main.py > logs/bot.log 2>&1 &
```

## 📝 Тесты

Все тесты обновлены под aiogram 3:

```bash
python3 tests/test_promo.py
python3 tests/test_post_with_image.py
python3 tests/test_post.py
```

## 🔍 Отличия в логах

Теперь логи выглядят так:
```
2026-01-29 11:29:54,282 - aiogram.dispatcher - INFO - Start polling
2026-01-29 11:29:54,399 - aiogram.dispatcher - INFO - Run polling for bot @LankaSkins_bot
```

Вместо:
```
2026-01-29 01:25:41,182 - telegram.ext.Application - INFO - Application started
```

## ⚠️ Важно

- Убедись что старые процессы python-telegram-bot остановлены
- Проверь что установлен aiogram 3.4.1 (не 2.x!)
- Все старые зависимости можно удалить

## 📚 Документация

- [Официальная документация aiogram 3](https://docs.aiogram.dev/en/latest/)
- [Примеры кода](https://github.com/aiogram/aiogram/tree/dev-3.x/examples)
- [Миграция с 2.x на 3.x](https://docs.aiogram.dev/en/latest/migration_2_to_3.html)

## 🎉 Результат

Бот стал быстрее, код чище, а разработка приятнее!
