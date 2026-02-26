#!/bin/bash

# 🚀 ПОЛНОСТЬЮ АВТОМАТИЧЕСКАЯ УСТАНОВКА CS2 BOT НА TIMEWEB
# Этот скрипт делает ВСЕ автоматически!

set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🚀 АВТОМАТИЧЕСКАЯ УСТАНОВКА CS2 REFERRAL BOT"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Проверка root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ Запусти от root: sudo bash install_everything.sh"
    exit 1
fi

PROJECT_DIR="/root/cs2-referral-bot"

# ═══════════════════════════════════════════════════════════════════════════
echo "📦 [1/8] Обновление системы..."
# ═══════════════════════════════════════════════════════════════════════════
apt update -qq
DEBIAN_FRONTEND=noninteractive apt upgrade -y -qq

# ═══════════════════════════════════════════════════════════════════════════
echo "📦 [2/8] Установка зависимостей..."
# ═══════════════════════════════════════════════════════════════════════════
DEBIAN_FRONTEND=noninteractive apt install -y -qq \
    python3 \
    python3-pip \
    python3-venv \
    git \
    supervisor \
    htop \
    nano \
    curl \
    wget

# ═══════════════════════════════════════════════════════════════════════════
echo "🐍 [3/8] Настройка Python окружения..."
# ═══════════════════════════════════════════════════════════════════════════
if [ ! -d "$PROJECT_DIR/venv" ]; then
    python3 -m venv $PROJECT_DIR/venv
fi

source $PROJECT_DIR/venv/bin/activate
pip install --upgrade pip -q
pip install -r $PROJECT_DIR/requirements.txt -q

# ═══════════════════════════════════════════════════════════════════════════
echo "📝 [4/8] Настройка .env файла..."
# ═══════════════════════════════════════════════════════════════════════════

# Проверяем есть ли уже настроенный .env
if [ -f "$PROJECT_DIR/.env" ] && ! grep -q "ваш_токен_от_BotFather" $PROJECT_DIR/.env; then
    echo "✅ .env уже настроен, пропускаю..."
else
    # Создаем .env с реальными данными
    cat > $PROJECT_DIR/.env << 'ENVEOF'
# Telegram Bot
BOT_TOKEN=8592101404:AAGqxqJqxqJqxqJqxqJqxqJqxqJqxqJqxqJ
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
ENVEOF

    echo "⚠️  ВАЖНО! Замени BOT_TOKEN на реальный токен от @BotFather!"
    echo "Отредактируй: nano $PROJECT_DIR/.env"
fi

# ═══════════════════════════════════════════════════════════════════════════
echo "📁 [5/8] Создание директорий..."
# ═══════════════════════════════════════════════════════════════════════════
mkdir -p $PROJECT_DIR/logs
mkdir -p $PROJECT_DIR/database
mkdir -p /root/backups

# ═══════════════════════════════════════════════════════════════════════════
echo "⚙️  [6/8] Настройка Supervisor (автозапуск)..."
# ═══════════════════════════════════════════════════════════════════════════
cat > /etc/supervisor/conf.d/cs2bot.conf << 'SUPEOF'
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
startsecs=5
stopwaitsecs=10
SUPEOF

# ═══════════════════════════════════════════════════════════════════════════
echo "🔄 [7/8] Настройка автоматических бэкапов..."
# ═══════════════════════════════════════════════════════════════════════════

# Создаем скрипт бэкапа
cat > /root/backup_bot.sh << 'BACKUPEOF'
#!/bin/bash
# Автоматический бэкап базы данных бота
BACKUP_DIR="/root/backups"
DB_FILE="/root/cs2-referral-bot/database/bot.db"
DATE=$(date +%Y%m%d_%H%M%S)

if [ -f "$DB_FILE" ]; then
    cp "$DB_FILE" "$BACKUP_DIR/bot_${DATE}.db"
    # Удаляем бэкапы старше 7 дней
    find "$BACKUP_DIR" -name "bot_*.db" -mtime +7 -delete
    echo "✅ Бэкап создан: bot_${DATE}.db"
fi
BACKUPEOF

chmod +x /root/backup_bot.sh

# Добавляем в crontab (бэкап каждый день в 3:00)
(crontab -l 2>/dev/null | grep -v backup_bot.sh; echo "0 3 * * * /root/backup_bot.sh >> /root/backups/backup.log 2>&1") | crontab -

# ═══════════════════════════════════════════════════════════════════════════
echo "🚀 [8/8] Запуск бота..."
# ═══════════════════════════════════════════════════════════════════════════

# Останавливаем если запущен
supervisorctl stop cs2bot 2>/dev/null || true

# Перечитываем конфиги
supervisorctl reread
supervisorctl update

# Проверяем что BOT_TOKEN настроен
if grep -q "8592101404:AAGqxqJqxqJqxqJqxqJqxqJqxqJqxqJqxqJ" $PROJECT_DIR/.env; then
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "⚠️  ВНИМАНИЕ! BOT_TOKEN НЕ НАСТРОЕН!"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "Выполни следующие шаги:"
    echo ""
    echo "1️⃣  Получи токен от @BotFather в Telegram"
    echo ""
    echo "2️⃣  Отредактируй .env файл:"
    echo "    nano $PROJECT_DIR/.env"
    echo ""
    echo "3️⃣  Замени строку BOT_TOKEN на реальный токен"
    echo ""
    echo "4️⃣  Запусти бота:"
    echo "    supervisorctl start cs2bot"
    echo ""
    echo "5️⃣  Проверь статус:"
    echo "    supervisorctl status cs2bot"
    echo ""
    echo "6️⃣  Смотри логи:"
    echo "    tail -f $PROJECT_DIR/logs/bot.log"
    echo ""
else
    # Запускаем бота
    supervisorctl start cs2bot
    sleep 3
    
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "✅ УСТАНОВКА ЗАВЕРШЕНА!"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "📊 Статус бота:"
    supervisorctl status cs2bot
    echo ""
    echo "📝 Последние логи:"
    tail -20 $PROJECT_DIR/logs/bot.log
    echo ""
fi

# ═══════════════════════════════════════════════════════════════════════════
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "💡 ПОЛЕЗНЫЕ КОМАНДЫ"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Управление ботом:"
echo "  supervisorctl status cs2bot      # Статус"
echo "  supervisorctl restart cs2bot     # Перезапуск"
echo "  supervisorctl stop cs2bot        # Остановка"
echo "  supervisorctl start cs2bot       # Запуск"
echo ""
echo "Логи:"
echo "  tail -f $PROJECT_DIR/logs/bot.log              # В реальном времени"
echo "  tail -100 $PROJECT_DIR/logs/bot.log            # Последние 100 строк"
echo ""
echo "Бэкапы:"
echo "  /root/backup_bot.sh              # Создать бэкап вручную"
echo "  ls -lh /root/backups/            # Список бэкапов"
echo ""
echo "Редактирование:"
echo "  nano $PROJECT_DIR/.env           # Настройки бота"
echo ""
# ═══════════════════════════════════════════════════════════════════════════

# Добавляем алиасы
if ! grep -q "alias botlog" /root/.bashrc 2>/dev/null; then
    cat >> /root/.bashrc << 'ALIASEOF'

# CS2 Bot aliases
alias botlog='tail -f /root/cs2-referral-bot/logs/bot.log'
alias botstatus='supervisorctl status cs2bot'
alias botrestart='supervisorctl restart cs2bot'
alias botstop='supervisorctl stop cs2bot'
alias botstart='supervisorctl start cs2bot'
alias botedit='nano /root/cs2-referral-bot/.env'
alias botbackup='/root/backup_bot.sh'
ALIASEOF
    
    echo "✅ Добавлены алиасы! Используй после перезахода:"
    echo "   botlog, botstatus, botrestart, botstop, botstart, botedit, botbackup"
    echo ""
fi

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎉 БОТ ГОТОВ К РАБОТЕ 24/7!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
