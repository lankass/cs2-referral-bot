"""
Админ-панель для управления ботом
Доступ только для ADMIN_USER_ID
"""
import logging
import os
from datetime import datetime, timedelta
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import Command
from aiogram.enums import ParseMode
from database.db import Database
from bot.news_poster import NewsPoster
from config.settings import ADMIN_USER_ID, CHANNEL_ID
import asyncio

logger = logging.getLogger(__name__)

router = Router()
db = Database()
news_poster = NewsPoster()


def is_admin(user_id: int) -> bool:
    """Проверка что пользователь админ"""
    return user_id == ADMIN_USER_ID


@router.message(Command('admin'))
async def admin_panel(message: Message):
    """Главная админ-панель"""
    user_id = message.from_user.id
    logger.info(f"Команда /admin от пользователя {user_id}")
    
    if not is_admin(user_id):
        logger.warning(f"Пользователь {user_id} попытался получить доступ к админке (не админ)")
        return
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Статистика", callback_data='admin_stats')],
        [InlineKeyboardButton(text="🤖 Статистика юзербота", callback_data='admin_userbot_stats')],
        [InlineKeyboardButton(text="📰 Запостить новость", callback_data='admin_post_news')],
        [InlineKeyboardButton(text="👥 Список пользователей", callback_data='admin_users')],
        [InlineKeyboardButton(text="🔗 Топ рефереров", callback_data='admin_top_refs')],
        [InlineKeyboardButton(text="💰 История скинов", callback_data='admin_skins_history')],
        [InlineKeyboardButton(text="📢 Рассылка", callback_data='admin_broadcast')],
        [InlineKeyboardButton(text="🗑 Очистить новости", callback_data='admin_clear_news')],
    ])
    
    await message.answer(
        "🔐 <b>АДМИН-ПАНЕЛЬ</b>\n\n"
        "Выбери действие:",
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )


@router.callback_query(F.data == 'admin_stats')
async def admin_stats(callback: CallbackQuery):
    """Общая статистика"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Доступ запрещен")
        return
    
    await callback.answer()
    
    # Получаем статистику
    total_users = await db.get_total_users()
    total_referrals = await db.get_total_referrals()
    total_skins = await db.get_total_skins_given()
    
    # Статистика канала
    try:
        chat = await callback.bot.get_chat(CHANNEL_ID)
        channel_info = (
            f"📺 <b>КАНАЛ @{chat.username}</b>\n"
            f"👥 Подписчиков: {chat.member_count if hasattr(chat, 'member_count') else 'Недоступно'}\n"
            f"📝 Название: {chat.title}\n\n"
        )
    except Exception as e:
        channel_info = "⚠️ Не удалось получить статистику канала\n\n"
    
    # Статистика за сегодня
    today_users = await db.get_users_registered_today()
    today_refs = await db.get_referrals_today()
    today_skins = await db.get_skins_given_today()
    
    # Статистика за неделю
    week_users = await db.get_users_registered_week()
    week_refs = await db.get_referrals_week()
    week_skins = await db.get_skins_given_week()
    
    stats_text = (
        "📊 <b>СТАТИСТИКА</b>\n\n"
        f"{channel_info}"
        "<b>🤖 Бот - Всего:</b>\n"
        f"👥 Пользователей: {total_users}\n"
        f"🔗 Рефералов: {total_referrals}\n"
        f"🎁 Выдано скинов: {total_skins}\n\n"
        "<b>За сегодня:</b>\n"
        f"👥 Новых юзеров: {today_users}\n"
        f"🔗 Новых рефералов: {today_refs}\n"
        f"🎁 Выдано скинов: {today_skins}\n\n"
        "<b>За неделю:</b>\n"
        f"👥 Новых юзеров: {week_users}\n"
        f"🔗 Новых рефералов: {week_refs}\n"
        f"🎁 Выдано скинов: {week_skins}\n\n"
        f"📅 Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Обновить", callback_data='admin_stats')],
        [InlineKeyboardButton(text="🔙 Назад", callback_data='admin_back')]
    ])
    
    await callback.message.edit_text(
        stats_text,
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )


@router.callback_query(F.data == 'admin_post_news')
async def admin_post_news(callback: CallbackQuery):
    """Запостить новость"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Доступ запрещен")
        return
    
    await callback.answer("⏳ Ищу новость...")
    
    try:
        # Получаем новость
        news = await news_poster.get_random_news()
        message = await news_poster.format_news_message(news)
        
        # Отправляем в канал
        bot = callback.bot
        
        if news.get('image'):
            await bot.send_photo(
                chat_id=CHANNEL_ID,
                photo=news['image'],
                caption=message,
                parse_mode=ParseMode.HTML
            )
        else:
            await bot.send_message(
                chat_id=CHANNEL_ID,
                text=message,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=False
            )
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Еще новость", callback_data='admin_post_news')],
            [InlineKeyboardButton(text="🔙 Назад", callback_data='admin_back')]
        ])
        
        await callback.message.edit_text(
            f"✅ <b>Новость запощена!</b>\n\n"
            f"📰 {news['title']}\n"
            f"🖼 Картинка: {'Да' if news.get('image') else 'Нет'}",
            reply_markup=keyboard,
            parse_mode=ParseMode.HTML
        )
        
    except Exception as e:
        logger.error(f"Ошибка постинга новости: {e}")
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Попробовать снова", callback_data='admin_post_news')],
            [InlineKeyboardButton(text="🔙 Назад", callback_data='admin_back')]
        ])
        
        await callback.message.edit_text(
            f"❌ <b>Ошибка постинга</b>\n\n{str(e)}",
            reply_markup=keyboard,
            parse_mode=ParseMode.HTML
        )


@router.callback_query(F.data == 'admin_users')
async def admin_users(callback: CallbackQuery):
    """Список последних пользователей"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Доступ запрещен")
        return
    
    await callback.answer()
    
    # Получаем последних 20 пользователей
    users = await db.get_recent_users(limit=20)
    
    if not users:
        text = "👥 <b>Пользователи</b>\n\nПока нет пользователей"
    else:
        text = f"👥 <b>Последние {len(users)} пользователей:</b>\n\n"
        
        for i, user in enumerate(users, 1):
            username = f"@{user['username']}" if user['username'] else "без username"
            ref_count = await db.get_referral_count(user['user_id'])
            
            text += (
                f"{i}. {user['first_name']} ({username})\n"
                f"   ID: <code>{user['user_id']}</code>\n"
                f"   Рефералов: {ref_count}\n"
                f"   Скинов: {user['skins_claimed']}\n\n"
            )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data='admin_back')]
    ])
    
    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )


@router.callback_query(F.data == 'admin_top_refs')
async def admin_top_refs(callback: CallbackQuery):
    """Топ рефереров"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Доступ запрещен")
        return
    
    await callback.answer()
    
    # Получаем топ рефереров
    top_refs = await db.get_top_referrers(limit=10)
    
    if not top_refs:
        text = "🔗 <b>Топ рефереров</b>\n\nПока нет рефереров"
    else:
        text = "🔗 <b>Топ-10 рефереров:</b>\n\n"
        
        medals = ['🥇', '🥈', '🥉']
        
        for i, ref in enumerate(top_refs, 1):
            medal = medals[i-1] if i <= 3 else f"{i}."
            user = await db.get_user(ref['referrer_id'])
            
            if user:
                username = f"@{user['username']}" if user['username'] else "без username"
                text += (
                    f"{medal} {user['first_name']} ({username})\n"
                    f"   Рефералов: {ref['count']}\n"
                    f"   Скинов получено: {user['skins_claimed']}\n\n"
                )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data='admin_back')]
    ])
    
    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )


@router.callback_query(F.data == 'admin_skins_history')
async def admin_skins_history(callback: CallbackQuery):
    """История выданных скинов"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Доступ запрещен")
        return
    
    await callback.answer()
    
    # Получаем последние транзакции
    transactions = await db.get_recent_transactions(limit=15)
    
    if not transactions:
        text = "💰 <b>История скинов</b>\n\nПока нет выданных скинов"
    else:
        text = f"💰 <b>Последние {len(transactions)} скинов:</b>\n\n"
        
        for i, tx in enumerate(transactions, 1):
            user = await db.get_user(tx['user_id'])
            username = f"@{user['username']}" if user and user['username'] else "без username"
            name = user['first_name'] if user else "Неизвестно"
            
            # Форматируем дату
            created_at = tx['created_at']
            if isinstance(created_at, str):
                date_str = created_at.split('.')[0]  # Убираем микросекунды
            else:
                date_str = created_at.strftime('%d.%m %H:%M')
            
            text += (
                f"{i}. {name} ({username})\n"
                f"   Скин: {tx['skin_name']}\n"
                f"   Цена: {tx['price_rub']/100:.2f}₽\n"
                f"   Дата: {date_str}\n\n"
            )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data='admin_back')]
    ])
    
    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )


@router.callback_query(F.data == 'admin_broadcast')
async def admin_broadcast(callback: CallbackQuery):
    """Рассылка сообщений"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Доступ запрещен")
        return
    
    await callback.answer()
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data='admin_back')]
    ])
    
    await callback.message.edit_text(
        "📢 <b>Рассылка</b>\n\n"
        "Отправь мне сообщение которое нужно разослать всем пользователям.\n\n"
        "Для отмены используй /admin",
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )


@router.callback_query(F.data == 'admin_clear_news')
async def admin_clear_news(callback: CallbackQuery):
    """Очистить базу новостей"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Доступ запрещен")
        return
    
    await callback.answer()
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Да, очистить", callback_data='admin_clear_news_confirm')],
        [InlineKeyboardButton(text="❌ Отмена", callback_data='admin_back')]
    ])
    
    await callback.message.edit_text(
        "🗑 <b>Очистка базы новостей</b>\n\n"
        "Это удалит все записи о запощенных новостях.\n"
        "Бот сможет постить их заново.\n\n"
        "Продолжить?",
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )


@router.callback_query(F.data == 'admin_clear_news_confirm')
async def admin_clear_news_confirm(callback: CallbackQuery):
    """Подтверждение очистки"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Доступ запрещен")
        return
    
    await callback.answer()
    
    try:
        count = await db.clear_old_news(days=0)  # Удаляем все
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад", callback_data='admin_back')]
        ])
        
        await callback.message.edit_text(
            f"✅ <b>База очищена!</b>\n\n"
            f"Удалено записей: {count}",
            reply_markup=keyboard,
            parse_mode=ParseMode.HTML
        )
    except Exception as e:
        logger.error(f"Ошибка очистки базы: {e}")
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад", callback_data='admin_back')]
        ])
        
        await callback.message.edit_text(
            f"❌ <b>Ошибка</b>\n\n{str(e)}",
            reply_markup=keyboard,
            parse_mode=ParseMode.HTML
        )


@router.callback_query(F.data == 'admin_back')
async def admin_back(callback: CallbackQuery):
    """Вернуться в главное меню админки"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Доступ запрещен")
        return
    
    await callback.answer()
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Статистика", callback_data='admin_stats')],
        [InlineKeyboardButton(text="🤖 Статистика юзербота", callback_data='admin_userbot_stats')],
        [InlineKeyboardButton(text="📰 Запостить новость", callback_data='admin_post_news')],
        [InlineKeyboardButton(text="👥 Список пользователей", callback_data='admin_users')],
        [InlineKeyboardButton(text="🔗 Топ рефереров", callback_data='admin_top_refs')],
        [InlineKeyboardButton(text="💰 История скинов", callback_data='admin_skins_history')],
        [InlineKeyboardButton(text="📢 Рассылка", callback_data='admin_broadcast')],
        [InlineKeyboardButton(text="🗑 Очистить новости", callback_data='admin_clear_news')],
    ])
    
    await callback.message.edit_text(
        "🔐 <b>АДМИН-ПАНЕЛЬ</b>\n\n"
        "Выбери действие:",
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )


@router.callback_query(F.data == 'admin_userbot_stats')
async def admin_userbot_stats(callback: CallbackQuery):
    """Статистика юзербота"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Доступ запрещен")
        return
    
    await callback.answer()
    
    # Читаем статистику массовой рассылки
    import json
    stats_file = 'mass_promo_stats.json'
    
    try:
        if os.path.exists(stats_file):
            with open(stats_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                messages_sent = data.get('messages_sent', 0)
                successful_sends = data.get('successful_sends', 0)
                failed_groups = data.get('failed_groups', [])
                last_update = data.get('last_update', '')
                
                # Форматируем дату
                if last_update:
                    try:
                        last_update_dt = datetime.fromisoformat(last_update)
                        last_update_str = last_update_dt.strftime('%d.%m.%Y %H:%M')
                    except:
                        last_update_str = last_update
                else:
                    last_update_str = 'Неизвестно'
                
                # Загружаем список групп для подсчета
                groups_file = 'found_groups.json'
                total_groups = 0
                if os.path.exists(groups_file):
                    with open(groups_file, 'r', encoding='utf-8') as gf:
                        groups_data = json.load(gf)
                        # Фильтруем как в скрипте (минимум 50 участников, исключаем 'other')
                        filtered_groups = [
                            g for g in groups_data.get('groups', [])
                            if g.get('members', 0) >= 50
                            and g.get('category') not in ['other']
                        ]
                        total_groups = len(filtered_groups)
                
                # Процент выполнения
                if total_groups > 0:
                    progress = int((successful_sends / total_groups) * 100)
                    progress_bar_filled = int((successful_sends / total_groups) * 20)
                    progress_bar = '█' * progress_bar_filled + '░' * (20 - progress_bar_filled)
                else:
                    progress = 0
                    progress_bar = '░' * 20
                
                stats_text = (
                    "🤖 <b>СТАТИСТИКА МАССОВОЙ РАССЫЛКИ</b>\n\n"
                    f"📊 <b>Общая статистика:</b>\n"
                    f"✅ Успешно отправлено: {successful_sends}\n"
                    f"❌ Не удалось: {len(failed_groups)}\n"
                    f"📤 Всего попыток: {messages_sent}\n"
                    f"🎯 Всего групп: {total_groups}\n\n"
                    f"📈 Прогресс: {progress}%\n"
                    f"{progress_bar}\n\n"
                    f"🕐 Последнее обновление:\n{last_update_str}\n\n"
                )
                
                # Список неудачных групп
                if failed_groups:
                    stats_text += "❌ <b>Не удалось отправить:</b>\n"
                    for group in failed_groups[:10]:  # Показываем первые 10
                        stats_text += f"• {group}\n"
                    if len(failed_groups) > 10:
                        stats_text += f"... и еще {len(failed_groups) - 10}\n"
                else:
                    stats_text += "✅ Все отправки успешны!"
                
        else:
            stats_text = (
                "🤖 <b>СТАТИСТИКА ЮЗЕРБОТА</b>\n\n"
                "⚠️ Юзербот еще не отправлял сообщения\n\n"
                "Запусти: python3 mass_promo_userbot.py"
            )
    except Exception as e:
        logger.error(f"Ошибка чтения статистики юзербота: {e}")
        stats_text = f"❌ Ошибка чтения статистики:\n{str(e)}"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Детали", callback_data='admin_userbot_details')],
        [InlineKeyboardButton(text="🔄 Обновить", callback_data='admin_userbot_stats')],
        [InlineKeyboardButton(text="🔙 Назад", callback_data='admin_back')]
    ])
    
    await callback.message.edit_text(
        stats_text,
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )


@router.callback_query(F.data == 'admin_userbot_details')
async def admin_userbot_details(callback: CallbackQuery):
    """Детальная информация о рассылке"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Доступ запрещен")
        return
    
    await callback.answer()
    
    import json
    
    try:
        # Читаем статистику
        stats_file = 'mass_promo_stats.json'
        groups_file = 'found_groups.json'
        
        if not os.path.exists(stats_file):
            await callback.message.edit_text(
                "⚠️ Нет данных о рассылке",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 Назад", callback_data='admin_userbot_stats')]
                ]),
                parse_mode=ParseMode.HTML
            )
            return
        
        with open(stats_file, 'r', encoding='utf-8') as f:
            stats = json.load(f)
        
        with open(groups_file, 'r', encoding='utf-8') as f:
            groups_data = json.load(f)
        
        successful_sends = stats.get('successful_sends', 0)
        failed_groups = stats.get('failed_groups', [])
        
        # Фильтруем группы как в скрипте
        all_groups = [
            g for g in groups_data.get('groups', [])
            if g.get('members', 0) >= 50
            and g.get('category') not in ['other']
        ]
        
        # Определяем успешные группы (те что не в failed)
        successful_groups = []
        for group in all_groups:
            group_id = group.get('username') or group.get('id')
            if group_id not in failed_groups and len(successful_groups) < successful_sends:
                successful_groups.append(group)
        
        # Формируем текст
        details_text = "📋 <b>ДЕТАЛИ РАССЫЛКИ</b>\n\n"
        
        # Успешные отправки
        if successful_groups:
            details_text += f"✅ <b>Успешно ({len(successful_groups)}):</b>\n"
            for group in successful_groups[:15]:  # Показываем первые 15
                group_id = group.get('username', f"ID: {group.get('id')}")
                members = group.get('members', 0)
                details_text += f"• {group_id} ({members:,} чел.)\n"
            if len(successful_groups) > 15:
                details_text += f"... и еще {len(successful_groups) - 15}\n"
            details_text += "\n"
        
        # Неудачные отправки
        if failed_groups:
            details_text += f"❌ <b>Не удалось ({len(failed_groups)}):</b>\n"
            for group in failed_groups[:15]:  # Показываем первые 15
                details_text += f"• {group}\n"
            if len(failed_groups) > 15:
                details_text += f"... и еще {len(failed_groups) - 15}\n"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад", callback_data='admin_userbot_stats')]
        ])
        
        await callback.message.edit_text(
            details_text,
            reply_markup=keyboard,
            parse_mode=ParseMode.HTML
        )
        
    except Exception as e:
        logger.error(f"Ошибка получения деталей: {e}")
        await callback.message.edit_text(
            f"❌ Ошибка: {str(e)}",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Назад", callback_data='admin_userbot_stats')]
            ]),
            parse_mode=ParseMode.HTML
        )
