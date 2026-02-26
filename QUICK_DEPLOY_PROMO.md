# ⚡️ Быстрый деплой промо-юзербота на Timeweb

## 🚀 За 2 минуты

### 1. Загрузи скрипт на сервер

```bash
# С твоего компьютера
scp deploy_promo_timeweb.sh root@YOUR_SERVER_IP:/root/
```

### 2. Запусти на сервере

```bash
# Подключись
ssh root@YOUR_SERVER_IP

# Запусти установку
bash /root/deploy_promo_timeweb.sh
```

### 3. Готово!

```bash
# Запусти рассылку
systemctl start promo-userbot

# Смотри логи
tail -f /root/promo/promo.log
```

## 📋 Полная инструкция

### Шаг 1: Подготовка локально

Убедись что у тебя есть:

```bash
ls -la userbot_session.session  # ✅ Сессия юзербота
ls -la found_groups.json         # ✅ Список групп
ls -la .env                      # ✅ Настройки
```

Если нет сессии:

```bash
python3 login_userbot.py
```

### Шаг 2: Загрузка на сервер

**Вариант А: Автоматически (весь проект)**

```bash
# Если проект уже на сервере в /root/cs2-referral-bot
ssh root@YOUR_SERVER_IP
cd /root/cs2-referral-bot
git pull  # Обнови код

# Запусти установку промо
bash deploy_promo_timeweb.sh
```

**Вариант Б: Вручную (только промо файлы)**

```bash
# Загрузи скрипт установки
scp deploy_promo_timeweb.sh root@YOUR_SERVER_IP:/root/

# Загрузи файлы промо
scp mass_promo_userbot.py root@YOUR_SERVER_IP:/root/cs2-referral-bot/
scp promo_userbot.py root@YOUR_SERVER_IP:/root/cs2-referral-bot/
scp found_groups.json root@YOUR_SERVER_IP:/root/cs2-referral-bot/
scp login_userbot.py root@YOUR_SERVER_IP:/root/cs2-referral-bot/
scp userbot_session.session root@YOUR_SERVER_IP:/root/cs2-referral-bot/
scp userbot_session.session-journal root@YOUR_SERVER_IP:/root/cs2-referral-bot/

# Подключись и запусти установку
ssh root@YOUR_SERVER_IP
bash /root/deploy_promo_timeweb.sh
```

### Шаг 3: Запуск

```bash
# Запусти сервис
systemctl start promo-userbot

# Проверь статус
systemctl status promo-userbot

# Смотри логи
tail -f /root/promo/promo.log
```

## 🎯 Управление

### Основные команды

```bash
# Запустить
systemctl start promo-userbot

# Остановить
systemctl stop promo-userbot

# Перезапустить
systemctl restart promo-userbot

# Статус
systemctl status promo-userbot

# Логи
tail -f /root/promo/promo.log

# Статистика
cat /root/promo/mass_promo_stats.json
```

### Алиасы (после перезахода)

```bash
promostart    # Запустить
promostop     # Остановить
promostatus   # Статус
promolog      # Логи
promostats    # Статистика
```

## 🔧 Настройка

### Изменить параметры рассылки

```bash
ssh root@YOUR_SERVER_IP
nano /root/promo/mass_promo_userbot.py
```

Измени:

```python
MIN_DELAY = 180              # Задержка между сообщениями (сек)
MAX_DELAY = 600              
MESSAGES_PER_SESSION = 30    # Сообщений за сессию
PAUSE_AFTER_SESSION = 3600   # Пауза после сессии (сек)
MIN_MEMBERS = 50             # Минимум участников в группе
```

Перезапусти:

```bash
systemctl restart promo-userbot
```

### Добавить новые группы

```bash
# Отредактируй JSON локально
nano found_groups.json

# Загрузи на сервер
scp found_groups.json root@YOUR_SERVER_IP:/root/promo/

# Перезапусти
ssh root@YOUR_SERVER_IP 'systemctl restart promo-userbot'
```

## 📊 Мониторинг

### Смотреть прогресс

```bash
# Логи в реальном времени
ssh root@YOUR_SERVER_IP 'tail -f /root/promo/promo.log'

# Последние 50 строк
ssh root@YOUR_SERVER_IP 'tail -50 /root/promo/promo.log'

# Статистика
ssh root@YOUR_SERVER_IP 'cat /root/promo/mass_promo_stats.json'
```

### Проверить что работает

```bash
# Процесс запущен?
ssh root@YOUR_SERVER_IP 'ps aux | grep mass_promo'

# Сервис активен?
ssh root@YOUR_SERVER_IP 'systemctl is-active promo-userbot'

# Когда последний раз отправлял?
ssh root@YOUR_SERVER_IP 'tail -1 /root/promo/promo.log'
```

## 🔄 Автозапуск

Чтобы юзербот запускался после перезагрузки сервера:

```bash
ssh root@YOUR_SERVER_IP 'systemctl enable promo-userbot'
```

Отключить автозапуск:

```bash
ssh root@YOUR_SERVER_IP 'systemctl disable promo-userbot'
```

## 🚨 Проблемы

### Сервис не запускается

```bash
# Проверь логи systemd
ssh root@YOUR_SERVER_IP 'journalctl -u promo-userbot -n 50'

# Проверь файлы
ssh root@YOUR_SERVER_IP 'ls -la /root/promo/'

# Запусти вручную для отладки
ssh root@YOUR_SERVER_IP
cd /root/promo
python3 mass_promo_userbot.py
```

### Сессия не авторизована

```bash
# Создай новую сессию на сервере
ssh root@YOUR_SERVER_IP
cd /root/promo
python3 login_userbot.py

# Перезапусти сервис
systemctl restart promo-userbot
```

### Нет файла found_groups.json

```bash
# Загрузи с компьютера
scp found_groups.json root@YOUR_SERVER_IP:/root/promo/

# Перезапусти
ssh root@YOUR_SERVER_IP 'systemctl restart promo-userbot'
```

## 💡 Советы

1. **Запускай ночью** - меньше конкуренции
2. **Проверяй логи** - следи за ошибками
3. **Обновляй группы** - добавляй новые
4. **Делай бэкапы** - сохраняй сессию
5. **Мониторь статистику** - смотри результаты

## 🎯 Быстрые команды

```bash
# Одной командой: загрузить и запустить
scp deploy_promo_timeweb.sh root@YOUR_SERVER_IP:/root/ && \
ssh root@YOUR_SERVER_IP 'bash /root/deploy_promo_timeweb.sh && systemctl start promo-userbot'

# Проверить статус
ssh root@YOUR_SERVER_IP 'systemctl status promo-userbot && tail -20 /root/promo/promo.log'

# Перезапустить и смотреть логи
ssh root@YOUR_SERVER_IP 'systemctl restart promo-userbot && tail -f /root/promo/promo.log'
```

---

**Готово! Юзербот работает на сервере 24/7 🚀**
