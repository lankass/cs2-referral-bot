#!/bin/bash

# 🚀 Скрипт автоматической установки CS2 Referral Bot на Timeweb Cloud
# Использование: bash deploy_timeweb.sh

set -e  # Останавливаться при ошибках

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🚀 CS2 Referral Bot - Установка на Timeweb"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Проверка что запущено от root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ Запусти скрипт от root: sudo bash deploy_timeweb.sh"
    exit 1
fi

# Определяем директорию проекта
PROJECT_DIR="/root/cs2-referral-bot"

echo "📦 Шаг 1/6: Обновление системы..."
apt update -qq
apt upgrade -y -qq

echo "📦 Шаг 2/6: Установка зависимостей..."
apt install -y -qq python3 python3-pip python3-venv git supervisor

echo "🐍 Шаг 3/6: Настройка Python окружения..."
if [ ! -d "$PROJECT_DIR/venv" ]; then
    python3 -m venv $PROJECT_DIR/venv
fi

source $PROJECT_DIR/venv/bin/activate
pip install --upgrade pip -q
pip install -r $PROJECT_DIR/requirements.txt -q

echo "📝 Шаг 4/6: Проверка .env файла..."
if [ ! -f "$PROJECT_DIR/.env" ]; then
    echo "⚠️  Файл .env не найден!"
    echo "Создаю из .env.example..."
    cp $PROJECT_DIR/.env.example $PROJECT_DIR/.env
    echo ""
    echo "❗️ ВАЖНО: Отредактируй файл .env перед запуском бота!"
    echo "nano $PROJECT_DIR/.env"
    echo ""
fi

echo "⚙️  Шаг 5/6: Настройка Supervisor..."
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

echo "🔄 Шаг 6/6: Запуск бота..."
supervisorctl reread
supervisorctl update

# Проверяем что .env заполнен
if grep -q "ваш_токен_от_BotFather" $PROJECT_DIR/.env; then
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "⚠️  ВНИМАНИЕ!"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "Файл .env не настроен!"
    echo ""
    echo "Выполни следующие шаги:"
    echo "1. Отредактируй .env файл:"
    echo "   nano $PROJECT_DIR/.env"
    echo ""
    echo "2. Заполни все переменные (BOT_TOKEN, API ключи и т.д.)"
    echo ""
    echo "3. Запусти бота:"
    echo "   supervisorctl start cs2bot"
    echo ""
    echo "4. Проверь статус:"
    echo "   supervisorctl status cs2bot"
    echo ""
else
    supervisorctl start cs2bot
    sleep 2
    
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "✅ Установка завершена!"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "📊 Статус бота:"
    supervisorctl status cs2bot
    echo ""
    echo "📝 Полезные команды:"
    echo "  • Статус:      supervisorctl status cs2bot"
    echo "  • Перезапуск:  supervisorctl restart cs2bot"
    echo "  • Остановка:   supervisorctl stop cs2bot"
    echo "  • Логи:        tail -f $PROJECT_DIR/logs/bot.log"
    echo ""
    echo "🔥 Бот работает 24/7!"
    echo ""
fi

# Добавляем алиасы в .bashrc
if ! grep -q "alias botlog" /root/.bashrc; then
    echo "" >> /root/.bashrc
    echo "# CS2 Bot aliases" >> /root/.bashrc
    echo "alias botlog='tail -f $PROJECT_DIR/logs/bot.log'" >> /root/.bashrc
    echo "alias botstatus='supervisorctl status cs2bot'" >> /root/.bashrc
    echo "alias botrestart='supervisorctl restart cs2bot'" >> /root/.bashrc
    echo "alias botstop='supervisorctl stop cs2bot'" >> /root/.bashrc
    echo "alias botstart='supervisorctl start cs2bot'" >> /root/.bashrc
    echo ""
    echo "💡 Добавлены алиасы! Используй после перезахода:"
    echo "   botlog, botstatus, botrestart, botstop, botstart"
fi
