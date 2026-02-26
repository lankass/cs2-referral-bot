#!/bin/bash

echo "🔄 ЖЕСТКИЙ ПЕРЕЗАПУСК БОТА..."
echo ""

# Показываем текущие процессы
echo "📋 Текущие процессы бота:"
ps aux | grep "[p]ython.*bot/main.py" || echo "Нет запущенных процессов"
echo ""

# Убиваем ВСЕ процессы Python с bot/main.py
echo "🔪 Убиваю ВСЕ процессы бота..."
pkill -9 -f "python.*bot/main.py" 2>/dev/null || true
pkill -9 -f "python3.*bot/main.py" 2>/dev/null || true
sleep 3

# Проверяем что процессы убиты
if pgrep -f "bot/main.py" > /dev/null; then
    echo "❌ ПРОЦЕССЫ ЕЩЕ ЖИВЫ! Убиваю через killall..."
    killall -9 python 2>/dev/null || true
    killall -9 python3 2>/dev/null || true
    sleep 3
fi

# Финальная проверка
if pgrep -f "bot/main.py" > /dev/null; then
    echo "❌ НЕ УДАЛОСЬ УБИТЬ ПРОЦЕССЫ!"
    echo "Запущенные процессы:"
    ps aux | grep "[p]ython.*bot/main.py"
    exit 1
fi

echo "✅ Все процессы убиты"
echo ""

# Проверяем версию кода
echo "🔍 Проверяю версию кода..."
cd "$(dirname "$0")"
python3 check_version.py
echo ""

# Запускаем бота
echo "🚀 Запускаю НОВУЮ версию бота..."
nohup python3 bot/main.py > logs/bot.log 2>&1 &
NEW_PID=$!

sleep 3

# Проверяем что бот запустился
if ps -p $NEW_PID > /dev/null; then
    echo "✅ Бот успешно запущен!"
    echo "📋 PID: $NEW_PID"
    echo ""
    echo "📊 Проверяю логи..."
    sleep 2
    tail -20 logs/bot.log | grep -E "(Автопостинг|минут|часов)" || echo "Логи еще не готовы"
else
    echo "❌ ОШИБКА ЗАПУСКА БОТА!"
    echo ""
    echo "Последние строки лога:"
    tail -30 logs/bot.log
    exit 1
fi

echo ""
echo "✅ ГОТОВО!"
echo ""
echo "Для просмотра логов: tail -f logs/bot.log"
