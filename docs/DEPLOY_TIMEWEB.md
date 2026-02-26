# 🚀 Деплой бота на Timeweb Cloud

## 📋 Что нужно

1. **API ключ Timeweb Cloud**: `eyJhbGciOiJSUzUxMiIsInR5cCI6IkpXVCIsImtpZCI6IjFrYnhacFJNQGJSI0tSbE1xS1lqIn0...`
2. **Сервер на Timeweb** (Ubuntu 20.04/22.04)
3. **SSH доступ** к серверу

---

## 🎯 Быстрый старт

### Шаг 1: Подключись к серверу

```bash
ssh root@ВАШ_IP_АДРЕС
```

### Шаг 2: Установи зависимости

```bash
# Обновляем систему
apt update && apt upgrade -y

# Устанавливаем Python 3.10+
apt install -y python3 python3-pip python3-venv git

# Устанавливаем supervisor для автозапуска
apt install -y supervisor

# Проверяем версию Python
python3 --version
```

### Шаг 3: Клонируй проект

```bash
# Переходим в домашнюю директорию
cd /root

# Клонируем репозиторий (или загружаем файлы)
git clone https://github.com/ВАШ_РЕПОЗИТОРИЙ/cs2-referral-bot.git
# ИЛИ загружаем через SCP/SFTP

cd cs2-referral-bot
```

### Шаг 4: Настрой окружение

```bash
# Создаем виртуальное окружение
python3 -m venv venv

# Активируем
source venv/bin/activate

# Устанавливаем зависимости
pip install --upgrade pip
pip install -r requirements.txt
```

### Шаг 5: Настрой .env файл

```bash
# Копируем пример
cp .env.example .env

# Редактируем (используй nano или vim)
nano .env
```

**Заполни все переменные:**

```env
# Telegram Bot
BOT_TOKEN=ваш_токен_от_BotFather
CHANNEL_ID=-1003739646266
CHANNEL_USERNAME=LankaCS2

# LIS-Skins API
LIS_SKINS_API_KEY=f3accb50-be41-423f-852a-5681604bc49a

# Bot Settings
ADMIN_USER_ID=733295336
MIN_SKIN_PRICE_RUB=500
MAX_SKIN_PRICE_RUB=1000
REFERRALS_REQUIRED=5
NEWS_POST_INTERVAL_MINUTES=53

# Database
DATABASE_PATH=database/bot.db
```

Сохрани: `Ctrl+O`, `Enter`, `Ctrl+X`

### Шаг 6: Проверь что бот работает

```bash
# Активируй окружение если не активировано
source venv/bin/activate

# Запусти бота вручную для теста
python3 bot/main.py
```

Если все ОК - увидишь:
```
INFO - Бот успешно запущен и готов к работе!
INFO - Start polling
```

Останови бота: `Ctrl+C`

---

## 🔄 Автозапуск через Supervisor

Чтобы бот работал **ВСЕГДА** (даже после перезагрузки сервера):

### Шаг 1: Создай конфиг Supervisor

```bash
nano /etc/supervisor/conf.d/cs2bot.conf
```

**Вставь этот конфиг:**

```ini
[program:cs2bot]
command=/root/cs2-referral-bot/venv/bin/python3 /root/cs2-referral-bot/bot/main.py
directory=/root/cs2-referral-bot
user=root
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/root/cs2-referral-bot/logs/bot.log
stdout_logfile_maxbytes=10MB
stdout_logfile_backups=3
environment=PYTHONUNBUFFERED=1
```

Сохрани: `Ctrl+O`, `Enter`, `Ctrl+X`

### Шаг 2: Запусти Supervisor

```bash
# Перечитываем конфиги
supervisorctl reread

# Обновляем
supervisorctl update

# Запускаем бота
supervisorctl start cs2bot

# Проверяем статус
supervisorctl status cs2bot
```

Должно быть: `cs2bot RUNNING`

---

## 📊 Управление ботом

### Основные команды

```bash
# Статус бота
supervisorctl status cs2bot

# Остановить бота
supervisorctl stop cs2bot

# Запустить бота
supervisorctl start cs2bot

# Перезапустить бота
supervisorctl restart cs2bot

# Посмотреть логи (последние 50 строк)
tail -50 /root/cs2-referral-bot/logs/bot.log

# Следить за логами в реальном времени
tail -f /root/cs2-referral-bot/logs/bot.log
```

### Обновление бота

```bash
# Останови бота
supervisorctl stop cs2bot

# Перейди в директорию
cd /root/cs2-referral-bot

# Активируй окружение
source venv/bin/activate

# Обнови код (если через git)
git pull

# Обнови зависимости (если изменились)
pip install -r requirements.txt

# Запусти бота
supervisorctl start cs2bot

# Проверь статус
supervisorctl status cs2bot
```

---

## 🔥 Быстрая установка (один скрипт)

Создай файл `deploy.sh` на сервере:

```bash
nano deploy.sh
```

Вставь:

```bash
#!/bin/bash

echo "🚀 Установка CS2 Referral Bot на Timeweb Cloud"

# Обновляем систему
echo "📦 Обновление системы..."
apt update && apt upgrade -y

# Устанавливаем зависимости
echo "📦 Установка зависимостей..."
apt install -y python3 python3-pip python3-venv git supervisor

# Создаем директорию
cd /root

# Устанавливаем Python пакеты
echo "📦 Установка Python окружения..."
python3 -m venv cs2-referral-bot/venv
source cs2-referral-bot/venv/bin/activate
pip install --upgrade pip
pip install -r cs2-referral-bot/requirements.txt

# Создаем конфиг supervisor
echo "⚙️ Настройка автозапуска..."
cat > /etc/supervisor/conf.d/cs2bot.conf << 'EOF'
[program:cs2bot]
command=/root/cs2-referral-bot/venv/bin/python3 /root/cs2-referral-bot/bot/main.py
directory=/root/cs2-referral-bot
user=root
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/root/cs2-referral-bot/logs/bot.log
stdout_logfile_maxbytes=10MB
stdout_logfile_backups=3
environment=PYTHONUNBUFFERED=1
EOF

# Запускаем supervisor
supervisorctl reread
supervisorctl update
supervisorctl start cs2bot

echo "✅ Установка завершена!"
echo "📊 Проверь статус: supervisorctl status cs2bot"
echo "📝 Логи: tail -f /root/cs2-referral-bot/logs/bot.log"
```

Сделай исполняемым и запусти:

```bash
chmod +x deploy.sh
./deploy.sh
```

---

## 🛠 Решение проблем

### Бот не запускается

```bash
# Проверь логи
tail -100 /root/cs2-referral-bot/logs/bot.log

# Проверь статус supervisor
supervisorctl status cs2bot

# Попробуй запустить вручную
cd /root/cs2-referral-bot
source venv/bin/activate
python3 bot/main.py
```

### Ошибка "ModuleNotFoundError"

```bash
# Переустанови зависимости
cd /root/cs2-referral-bot
source venv/bin/activate
pip install --upgrade -r requirements.txt
supervisorctl restart cs2bot
```

### База данных заблокирована

```bash
# Останови бота
supervisorctl stop cs2bot

# Удали lock файл если есть
rm -f /root/cs2-referral-bot/database/bot.db-journal

# Запусти снова
supervisorctl start cs2bot
```

### Бот падает постоянно

```bash
# Проверь что .env файл заполнен правильно
cat /root/cs2-referral-bot/.env

# Проверь что BOT_TOKEN правильный
# Проверь что LIS_SKINS_API_KEY правильный
```

---

## 📈 Мониторинг

### Проверка работы бота

```bash
# Статус процесса
supervisorctl status cs2bot

# Использование ресурсов
top -p $(pgrep -f "bot/main.py")

# Размер логов
du -h /root/cs2-referral-bot/logs/

# Размер базы данных
du -h /root/cs2-referral-bot/database/bot.db
```

### Автоматическая очистка логов

Добавь в crontab:

```bash
crontab -e
```

Добавь строку:

```
0 0 * * 0 find /root/cs2-referral-bot/logs -name "*.log" -mtime +30 -delete
```

Это будет удалять логи старше 30 дней каждое воскресенье в полночь.

---

## 🎉 Готово!

Бот теперь работает 24/7 на сервере Timeweb Cloud!

**Полезные ссылки:**
- Панель Timeweb: https://timeweb.cloud/
- Логи бота: `/root/cs2-referral-bot/logs/bot.log`
- База данных: `/root/cs2-referral-bot/database/bot.db`

**Команды для быстрого доступа:**

```bash
# Алиасы (добавь в ~/.bashrc)
alias botlog='tail -f /root/cs2-referral-bot/logs/bot.log'
alias botstatus='supervisorctl status cs2bot'
alias botrestart='supervisorctl restart cs2bot'
alias botupdate='cd /root/cs2-referral-bot && git pull && supervisorctl restart cs2bot'
```

После добавления алиасов:

```bash
source ~/.bashrc
```

Теперь можешь просто писать `botlog` чтобы смотреть логи! 🔥
