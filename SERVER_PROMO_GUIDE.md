# 🚀 Запуск промо-юзербота на сервере

## Быстрый старт

### 1. Загрузи на сервер

```bash
./deploy_promo.sh
```

Введи данные сервера:
- IP адрес
- Пользователь (обычно `root`)
- Путь (например `/root/promo`)

### 2. Запусти на сервере

```bash
# Подключись к серверу
ssh root@YOUR_SERVER_IP

# Перейди в папку
cd /root/promo

# Запусти
python3 mass_promo_userbot.py
```

## 🔧 Автоматический запуск (systemd)

После деплоя создается systemd сервис. Управление:

### Запустить

```bash
ssh root@YOUR_SERVER_IP 'systemctl start promo-userbot'
```

### Остановить

```bash
ssh root@YOUR_SERVER_IP 'systemctl stop promo-userbot'
```

### Статус

```bash
ssh root@YOUR_SERVER_IP 'systemctl status promo-userbot'
```

### Логи в реальном времени

```bash
ssh root@YOUR_SERVER_IP 'tail -f /root/promo/promo.log'
```

### Автозапуск при перезагрузке

```bash
ssh root@YOUR_SERVER_IP 'systemctl enable promo-userbot'
```

## 📊 Мониторинг

### Смотреть логи

```bash
ssh root@YOUR_SERVER_IP 'cat /root/promo/promo.log'
```

### Статистика

```bash
ssh root@YOUR_SERVER_IP 'cat /root/promo/mass_promo_stats.json'
```

### Проверить что работает

```bash
ssh root@YOUR_SERVER_IP 'ps aux | grep mass_promo'
```

## 🔄 Обновление

Если изменил код локально:

```bash
# 1. Останови сервис
ssh root@YOUR_SERVER_IP 'systemctl stop promo-userbot'

# 2. Загрузи новые файлы
./deploy_promo.sh

# 3. Запусти снова
ssh root@YOUR_SERVER_IP 'systemctl start promo-userbot'
```

## 🎯 Режимы работы

### Режим 1: Массовая рассылка (один раз)

```bash
ssh root@YOUR_SERVER_IP
cd /root/promo
python3 mass_promo_userbot.py
```

Отправит сообщения во все группы из JSON и остановится.

### Режим 2: Бесконечная рассылка

```bash
ssh root@YOUR_SERVER_IP
cd /root/promo
python3 promo_userbot.py
```

Будет отправлять сообщения бесконечно (20 в день).

### Режим 3: Через systemd (рекомендуется)

```bash
ssh root@YOUR_SERVER_IP 'systemctl start promo-userbot'
```

Автоматически перезапустится при ошибках.

## 🛠 Настройка расписания (cron)

Если хочешь запускать по расписанию:

```bash
# Подключись к серверу
ssh root@YOUR_SERVER_IP

# Открой crontab
crontab -e

# Добавь задачу (например, каждый понедельник в 10:00)
0 10 * * 1 cd /root/promo && python3 mass_promo_userbot.py >> /root/promo/cron.log 2>&1
```

Примеры расписаний:

```bash
# Каждый день в 9:00
0 9 * * * cd /root/promo && python3 mass_promo_userbot.py

# Каждый понедельник и пятницу в 14:00
0 14 * * 1,5 cd /root/promo && python3 mass_promo_userbot.py

# Каждые 6 часов
0 */6 * * * cd /root/promo && python3 mass_promo_userbot.py
```

## 📱 Уведомления в Telegram

Создай скрипт для уведомлений:

```bash
ssh root@YOUR_SERVER_IP
cd /root/promo
nano notify.sh
```

Вставь:

```bash
#!/bin/bash
BOT_TOKEN="YOUR_BOT_TOKEN"
CHAT_ID="YOUR_CHAT_ID"
MESSAGE="$1"

curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage" \
    -d chat_id="${CHAT_ID}" \
    -d text="${MESSAGE}"
```

Используй:

```bash
# После завершения рассылки
python3 mass_promo_userbot.py && ./notify.sh "✅ Рассылка завершена!"
```

## 🔐 Безопасность

### Защити файлы

```bash
ssh root@YOUR_SERVER_IP
cd /root/promo
chmod 600 .env
chmod 600 userbot_session.session
```

### Проверь что сессия работает

```bash
ssh root@YOUR_SERVER_IP
cd /root/promo
python3 -c "from telethon import TelegramClient; import asyncio; client = TelegramClient('userbot_session', 32422733, '2bf5f1ca6e469c98e4f7d0df0470fe78'); asyncio.run(client.connect()); print('✅ OK' if asyncio.run(client.is_user_authorized()) else '❌ NOT AUTH')"
```

## 🚨 Устранение проблем

### Сервис не запускается

```bash
# Проверь логи systemd
ssh root@YOUR_SERVER_IP 'journalctl -u promo-userbot -n 50'

# Проверь права
ssh root@YOUR_SERVER_IP 'ls -la /root/promo/'

# Проверь Python
ssh root@YOUR_SERVER_IP 'python3 --version'
```

### Сессия не авторизована

```bash
# Создай новую сессию на сервере
ssh root@YOUR_SERVER_IP
cd /root/promo
python3 login_userbot.py
```

### FloodWait ошибки

Это нормально! Telegram ограничивает частоту. Скрипт автоматически подождет.

### Нет интернета на сервере

```bash
# Проверь подключение
ssh root@YOUR_SERVER_IP 'ping -c 3 telegram.org'
```

## 📈 Оптимизация

### Для максимальной эффективности:

1. **Используй несколько серверов** - распредели нагрузку
2. **Разные аккаунты** - по аккаунту на сервер
3. **Разное время** - запускай в разное время суток
4. **Мониторинг** - следи за статистикой

### Пример с 3 серверами:

**Сервер 1** - группы 1-25 (понедельник 10:00)
**Сервер 2** - группы 26-50 (среда 14:00)
**Сервер 3** - группы 51-73 (пятница 18:00)

## 💡 Советы

1. **Запускай ночью** - меньше конкуренции
2. **Проверяй логи** - следи за ошибками
3. **Обновляй группы** - добавляй новые в JSON
4. **Тестируй локально** - перед деплоем на сервер
5. **Делай бэкапы** - сохраняй сессию и статистику

## 🎯 Быстрые команды

```bash
# Алиасы для удобства (добавь в ~/.bashrc на сервере)
alias promo-start='systemctl start promo-userbot'
alias promo-stop='systemctl stop promo-userbot'
alias promo-status='systemctl status promo-userbot'
alias promo-logs='tail -f /root/promo/promo.log'
alias promo-stats='cat /root/promo/mass_promo_stats.json'
```

После добавления:

```bash
source ~/.bashrc
```

Теперь можно:

```bash
ssh root@YOUR_SERVER_IP 'promo-start'
ssh root@YOUR_SERVER_IP 'promo-logs'
```

---

**Готово! Юзербот работает на сервере 24/7 🚀**
