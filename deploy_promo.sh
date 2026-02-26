#!/bin/bash
# Деплой промо-юзербота на сервер

echo "╔══════════════════════════════════════════════════════════╗"
echo "║          ДЕПЛОЙ ПРОМО-ЮЗЕРБОТА НА СЕРВЕР                ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""

# Проверка что есть все нужные файлы
echo "📋 Проверка файлов..."
required_files=(
    "mass_promo_userbot.py"
    "promo_userbot.py"
    "found_groups.json"
    "login_userbot.py"
    ".env"
    "userbot_session.session"
)

missing_files=()
for file in "${required_files[@]}"; do
    if [ ! -f "$file" ]; then
        missing_files+=("$file")
    fi
done

if [ ${#missing_files[@]} -gt 0 ]; then
    echo "❌ Не хватает файлов:"
    for file in "${missing_files[@]}"; do
        echo "   - $file"
    done
    echo ""
    echo "Создай недостающие файлы и запусти снова"
    exit 1
fi

echo "✅ Все файлы на месте"
echo ""

# Запрос данных сервера
read -p "🌐 IP адрес сервера: " SERVER_IP
read -p "👤 Пользователь (обычно root): " SERVER_USER
read -p "📁 Путь на сервере (например /root/promo): " SERVER_PATH

echo ""
echo "📦 Загружаю файлы на сервер..."

# Создаем директорию на сервере
ssh ${SERVER_USER}@${SERVER_IP} "mkdir -p ${SERVER_PATH}"

# Загружаем файлы
scp mass_promo_userbot.py ${SERVER_USER}@${SERVER_IP}:${SERVER_PATH}/
scp promo_userbot.py ${SERVER_USER}@${SERVER_IP}:${SERVER_PATH}/
scp found_groups.json ${SERVER_USER}@${SERVER_IP}:${SERVER_PATH}/
scp login_userbot.py ${SERVER_USER}@${SERVER_IP}:${SERVER_PATH}/
scp .env ${SERVER_USER}@${SERVER_IP}:${SERVER_PATH}/
scp userbot_session.session ${SERVER_USER}@${SERVER_IP}:${SERVER_PATH}/
scp userbot_session.session-journal ${SERVER_USER}@${SERVER_IP}:${SERVER_PATH}/ 2>/dev/null || true
scp run_promo.sh ${SERVER_USER}@${SERVER_IP}:${SERVER_PATH}/

echo "✅ Файлы загружены"
echo ""

# Создаем systemd сервис
echo "⚙️  Создаю systemd сервис..."

ssh ${SERVER_USER}@${SERVER_IP} "cat > /etc/systemd/system/promo-userbot.service << 'EOF'
[Unit]
Description=Promo Userbot для CS2 бота
After=network.target

[Service]
Type=simple
User=${SERVER_USER}
WorkingDirectory=${SERVER_PATH}
ExecStart=/usr/bin/python3 ${SERVER_PATH}/mass_promo_userbot.py
Restart=on-failure
RestartSec=300
StandardOutput=append:${SERVER_PATH}/promo.log
StandardError=append:${SERVER_PATH}/promo.log

[Install]
WantedBy=multi-user.target
EOF"

echo "✅ Сервис создан"
echo ""

# Устанавливаем зависимости
echo "📦 Устанавливаю зависимости на сервере..."
ssh ${SERVER_USER}@${SERVER_IP} "cd ${SERVER_PATH} && pip3 install telethon python-dotenv"

echo "✅ Зависимости установлены"
echo ""

# Перезагружаем systemd
ssh ${SERVER_USER}@${SERVER_IP} "systemctl daemon-reload"

echo "╔══════════════════════════════════════════════════════════╗"
echo "║                    ДЕПЛОЙ ЗАВЕРШЕН                       ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""
echo "🎯 Управление сервисом:"
echo ""
echo "   Запустить:"
echo "   ssh ${SERVER_USER}@${SERVER_IP} 'systemctl start promo-userbot'"
echo ""
echo "   Остановить:"
echo "   ssh ${SERVER_USER}@${SERVER_IP} 'systemctl stop promo-userbot'"
echo ""
echo "   Статус:"
echo "   ssh ${SERVER_USER}@${SERVER_IP} 'systemctl status promo-userbot'"
echo ""
echo "   Логи:"
echo "   ssh ${SERVER_USER}@${SERVER_IP} 'tail -f ${SERVER_PATH}/promo.log'"
echo ""
echo "   Автозапуск при перезагрузке:"
echo "   ssh ${SERVER_USER}@${SERVER_IP} 'systemctl enable promo-userbot'"
echo ""
echo "🚀 Готово! Запусти сервис командой выше"
