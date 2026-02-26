#!/bin/bash
# Скрипт для запуска рассылки

echo "╔══════════════════════════════════════════════════════════╗"
echo "║          ПРОМО ЮЗЕРБОТ - МЕНЮ ЗАПУСКА                   ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""
echo "Выбери режим:"
echo ""
echo "1) 🚀 МАССОВАЯ РАССЫЛКА (все группы из JSON)"
echo "2) 🎯 ОБЫЧНАЯ РАССЫЛКА (случайные группы, бесконечно)"
echo "3) 📊 СТАТИСТИКА"
echo "4) 🔐 ЛОГИН (создать сессию)"
echo "5) ❌ ВЫХОД"
echo ""
read -p "Введи номер: " choice

case $choice in
    1)
        echo ""
        echo "🚀 Запускаю массовую рассылку..."
        python3 mass_promo_userbot.py
        ;;
    2)
        echo ""
        echo "🎯 Запускаю обычную рассылку..."
        python3 promo_userbot.py
        ;;
    3)
        echo ""
        echo "📊 СТАТИСТИКА:"
        echo ""
        if [ -f "mass_promo_stats.json" ]; then
            cat mass_promo_stats.json
        else
            echo "Статистика пока пуста"
        fi
        echo ""
        ;;
    4)
        echo ""
        echo "🔐 Запускаю логин..."
        python3 login_userbot.py
        ;;
    5)
        echo "👋 Пока!"
        exit 0
        ;;
    *)
        echo "❌ Неверный выбор"
        exit 1
        ;;
esac
