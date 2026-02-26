#!/bin/bash

# 🚀 Скрипт установки промо-юзербота на Timeweb Cloud
# Использование: bash deploy_promo_timeweb.sh

set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🚀 Промо-юзербот - Установка на Timeweb"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Проверка что запущено от root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ Запусти скрипт от root: sudo bash deploy_promo_timeweb.sh"
    exit 1
fi

PROJECT_DIR="/root/cs2-referral-bot"
PROMO_DIR="/root/promo"

echo "📦 Шаг 1/5: Создание директории..."
mkdir -p $PROMO_DIR

echo "📋 Шаг 2/5: Копирование файлов..."
cp $PROJECT_DIR/mass_promo_userbot.py $PROMO_DIR/
cp $PROJECT_DIR/promo_userbot.py $PROMO_DIR/
cp $PROJECT_DIR/found_groups.json $PROMO_DIR/
cp $PROJECT_DIR/login_userbot.py $PROMO_DIR/
cp $PROJECT_DIR/.env $PROMO_DIR/
cp $PROJECT_DIR/run_promo.sh $PROMO_DIR/
chmod +x $PROMO_DIR/run_promo.sh

# Копируем сессию если есть
if [ -f "$PROJECT_DIR/userbot_session.session" ]; then
    cp $PROJECT_DIR/userbot_session.session $PROMO_DIR/
    cp $PROJECT_DIR/userbot_session.session-journal $PROMO_DIR/ 2>/dev/null || true
    echo "✅ Сессия скопирована"
else
    echo "⚠️  Сессия не найдена! Создай её: python3 login_userbot.py"
fi

echo "📦 Шаг 3/5: Установка зависимостей..."
pip3 install telethon python-dotenv

echo "⚙️  Шаг 4/5: Создание systemd сервиса..."
cat > /etc/systemd/system/promo-userbot.service << EOF
[Unit]
Description=Promo Userbot для CS2 бота
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$PROMO_DIR
ExecStart=/usr/bin/python3 $PROMO_DIR/mass_promo_userbot.py
Restart=on-failure
RestartSec=300
StandardOutput=append:$PROMO_DIR/promo.log
StandardError=append:$PROMO_DIR/promo.log

[Install]
WantedBy=multi-user.target
EOF

echo "🔄 Шаг 5/5: Настройка сервиса..."
systemctl daemon-reload

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Установка завершена!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Проверяем сессию
if [ -f "$PROMO_DIR/userbot_session.session" ]; then
    echo "📊 Управление сервисом:"
    echo ""
    echo "  Запустить:"
    echo "    systemctl start promo-userbot"
    echo ""
    echo "  Остановить:"
    echo "    systemctl stop promo-userbot"
    echo ""
    echo "  Статус:"
    echo "    systemctl status promo-userbot"
    echo ""
    echo "  Логи:"
    echo "    tail -f $PROMO_DIR/promo.log"
    echo ""
    echo "  Автозапуск:"
    echo "    systemctl enable promo-userbot"
    echo ""
    echo "🚀 Готово! Запусти: systemctl start promo-userbot"
else
    echo "⚠️  ВНИМАНИЕ: Сессия не найдена!"
    echo ""
    echo "Создай сессию:"
    echo "  cd $PROMO_DIR"
    echo "  python3 login_userbot.py"
    echo ""
    echo "Потом запусти сервис:"
    echo "  systemctl start promo-userbot"
fi

echo ""

# Добавляем алиасы
if ! grep -q "alias promolog" /root/.bashrc; then
    echo "" >> /root/.bashrc
    echo "# Promo Userbot aliases" >> /root/.bashrc
    echo "alias promolog='tail -f $PROMO_DIR/promo.log'" >> /root/.bashrc
    echo "alias promostatus='systemctl status promo-userbot'" >> /root/.bashrc
    echo "alias promorestart='systemctl restart promo-userbot'" >> /root/.bashrc
    echo "alias promostop='systemctl stop promo-userbot'" >> /root/.bashrc
    echo "alias promostart='systemctl start promo-userbot'" >> /root/.bashrc
    echo "alias promostats='cat $PROMO_DIR/mass_promo_stats.json'" >> /root/.bashrc
    echo ""
    echo "💡 Добавлены алиасы! Используй после перезахода:"
    echo "   promolog, promostatus, promostart, promostop, promostats"
fi
