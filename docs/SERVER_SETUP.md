# Настройка на сервере

## 1. Подготовка сервера

```bash
# Обновляем систему
sudo apt update && sudo apt upgrade -y

# Устанавливаем Python 3.11+
sudo apt install python3 python3-pip python3-venv -y

# Устанавливаем git
sudo apt install git -y

# Устанавливаем screen для фоновых процессов
sudo apt install screen -y
```

## 2. Клонирование проекта

```bash
# Переходим в домашнюю директорию
cd ~

# Клонируем проект (или загружаем через scp/sftp)
git clone YOUR_REPO_URL cs2-bot
cd cs2-bot

# Или если загружаешь вручную:
# scp -r /path/to/cs2-referral-bot user@server:/home/user/cs2-bot
```

## 3. Установка зависимостей

```bash
# Создаем виртуальное окружение
python3 -m venv venv

# Активируем
source venv/bin/activate

# Устанавливаем зависимости
pip install -r requirements.txt
```

## 4. Настройка .env

```bash
# Копируем пример
cp .env.example .env

# Редактируем
nano .env
```

Заполни все переменные:
```env
# Основной бот
BOT_TOKEN=your_bot_token
CHANNEL_ID=-1003739646266
CHANNEL_USERNAME=LankaCS2
ADMIN_USER_ID=733295336

# LIS-SKINS API
LIS_SKINS_API_KEY=f3accb50-be41-423f-852a-5681604bc49a

# Userbot для воровства контента (заполнишь позже)
USERBOT_API_ID=
USERBOT_API_HASH=
USERBOT_PHONE=

# Промо-бот (заполнишь позже)
PROMO_API_ID=
PROMO_API_HASH=
PROMO_PHONE=
```

## 5. Запуск основного бота

```bash
# Создаем screen сессию
screen -S cs2bot

# Активируем venv
source venv/bin/activate

# Запускаем бота
python3 bot/main.py

# Отключаемся от screen: Ctrl+A, затем D
# Вернуться: screen -r cs2bot
```

## 6. Настройка userbot для воровства контента

```bash
# Создаем новую screen сессию
screen -S userbot

# Активируем venv
source venv/bin/activate

# Запускаем userbot (первый раз - для авторизации)
python3 userbot.py

# Вводишь номер телефона
# Вводишь код из SMS
# После успешной авторизации: Ctrl+C

# Редактируем .env и добавляем данные userbot
nano .env

# Запускаем снова
python3 userbot.py

# Отключаемся: Ctrl+A, затем D
```

## 7. Настройка промо-бота

**ВАЖНО: Используй ОТДЕЛЬНЫЙ аккаунт Telegram!**

### Получение API credentials:
1. Иди на https://my.telegram.org
2. Войди под НОВЫМ аккаунтом (не основным!)
3. API Development Tools
4. Создай приложение
5. Скопируй API_ID и API_HASH

### Запуск:

```bash
# Редактируем promo_bot.py
nano promo_bot.py

# Заполняем:
API_ID = 'твой_api_id'
API_HASH = 'твой_api_hash'
PHONE = '+твой_номер'

# Добавляем чаты куда постить
TARGET_CHATS = [
    '@cs2_chat_1',
    '@csgo_skins_chat',
    # и т.д.
]

# Создаем screen сессию
screen -S promobot

# Активируем venv
source venv/bin/activate

# Запускаем (первый раз - авторизация)
python3 promo_bot.py

# Вводишь код из SMS
# После авторизации бот начнет постить

# Отключаемся: Ctrl+A, затем D
```

## 8. Управление процессами

```bash
# Посмотреть все screen сессии
screen -ls

# Подключиться к сессии
screen -r cs2bot      # основной бот
screen -r userbot     # воровство контента
screen -r promobot    # промо-бот

# Остановить процесс в screen
# Подключись к сессии и нажми Ctrl+C

# Убить screen сессию
screen -X -S cs2bot quit
```

## 9. Автозапуск при перезагрузке (systemd)

### Основной бот:

```bash
sudo nano /etc/systemd/system/cs2bot.service
```

```ini
[Unit]
Description=CS2 Referral Bot
After=network.target

[Service]
Type=simple
User=YOUR_USERNAME
WorkingDirectory=/home/YOUR_USERNAME/cs2-bot
Environment="PATH=/home/YOUR_USERNAME/cs2-bot/venv/bin"
ExecStart=/home/YOUR_USERNAME/cs2-bot/venv/bin/python3 bot/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Активируем
sudo systemctl daemon-reload
sudo systemctl enable cs2bot
sudo systemctl start cs2bot

# Проверяем статус
sudo systemctl status cs2bot

# Логи
sudo journalctl -u cs2bot -f
```

### Userbot:

```bash
sudo nano /etc/systemd/system/userbot.service
```

```ini
[Unit]
Description=CS2 Content Stealer Userbot
After=network.target

[Service]
Type=simple
User=YOUR_USERNAME
WorkingDirectory=/home/YOUR_USERNAME/cs2-bot
Environment="PATH=/home/YOUR_USERNAME/cs2-bot/venv/bin"
ExecStart=/home/YOUR_USERNAME/cs2-bot/venv/bin/python3 userbot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable userbot
sudo systemctl start userbot
sudo systemctl status userbot
```

### Промо-бот:

```bash
sudo nano /etc/systemd/system/promobot.service
```

```ini
[Unit]
Description=CS2 Promo Bot
After=network.target

[Service]
Type=simple
User=YOUR_USERNAME
WorkingDirectory=/home/YOUR_USERNAME/cs2-bot
Environment="PATH=/home/YOUR_USERNAME/cs2-bot/venv/bin"
ExecStart=/home/YOUR_USERNAME/cs2-bot/venv/bin/python3 promo_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable promobot
sudo systemctl start promobot
sudo systemctl status promobot
```

## 10. Мониторинг

```bash
# Логи основного бота
tail -f logs/bot.log

# Логи systemd
sudo journalctl -u cs2bot -f
sudo journalctl -u userbot -f
sudo journalctl -u promobot -f

# Использование ресурсов
htop
```

## 11. Обновление кода

```bash
# Останавливаем все
sudo systemctl stop cs2bot userbot promobot

# Обновляем код
cd ~/cs2-bot
git pull
# или загружаешь новые файлы через scp

# Обновляем зависимости
source venv/bin/activate
pip install -r requirements.txt --upgrade

# Запускаем обратно
sudo systemctl start cs2bot userbot promobot

# Проверяем
sudo systemctl status cs2bot userbot promobot
```

## 12. Бэкапы

```bash
# Бэкап базы данных
cp database/bot.db database/bot.db.backup.$(date +%Y%m%d)

# Автоматический бэкап (cron)
crontab -e

# Добавь строку (бэкап каждый день в 3:00)
0 3 * * * cp /home/YOUR_USERNAME/cs2-bot/database/bot.db /home/YOUR_USERNAME/cs2-bot/database/bot.db.backup.$(date +\%Y\%m\%d)
```

## Troubleshooting

### Бот не запускается:
```bash
# Проверь логи
sudo journalctl -u cs2bot -n 50

# Проверь права
ls -la bot/main.py

# Проверь .env
cat .env
```

### Userbot не авторизуется:
```bash
# Удали старую сессию
rm userbot_session.session

# Запусти заново
python3 userbot.py
```

### Промо-бот забанили:
- Используй другой аккаунт
- Увеличь интервалы между постами
- Уменьши количество чатов
- Меняй тексты сообщений

### База данных повреждена:
```bash
# Восстанови из бэкапа
cp database/bot.db.backup.YYYYMMDD database/bot.db
```
