import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.constants import ParseMode
from database.db import Database
from bot.market_api import MarketAPI
from config.settings import CHANNEL_ID, CHANNEL_USERNAME, REFERRALS_REQUIRED
import re

logger = logging.getLogger(__name__)

db = Database()
market = MarketAPI()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user = update.effective_user
    
    # Логируем информацию о сообщении для отладки
    if update.message and update.message.forward_from_chat:
        logger.info(f"Переслано из чата: ID={update.message.forward_from_chat.id}, Title={update.message.forward_from_chat.title}")
        await update.message.reply_text(
            f"ID канала: <code>{update.message.forward_from_chat.id}</code>\n"
            f"Название: {update.message.forward_from_chat.title}",
            parse_mode=ParseMode.HTML
        )
        return
    
    # Проверяем существует ли пользователь
    user_exists = await db.get_user(user.id)
    
    if not user_exists:
        # Новый пользователь - просто регистрируем
        await db.add_user(user.id, user.username, user.first_name, None)
    
    # Приветственное сообщение
    keyboard = [
        [InlineKeyboardButton("📊 Мой профиль", callback_data='profile')],
        [InlineKeyboardButton("🔗 Реферальная ссылка", callback_data='referral')],
        [InlineKeyboardButton("🔗 Указать Trade URL", callback_data='set_tradeurl')],
        [InlineKeyboardButton("🎁 Получить скин", callback_data='claim')],
        [InlineKeyboardButton("📢 Подписаться на канал", url=f"https://t.me/{CHANNEL_USERNAME}")],
        [InlineKeyboardButton("❓ Помощь", callback_data='help')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_text = (
        f"👋 Привет, {user.first_name}!\n\n"
        f"🎁 <b>Получи бесплатный скин CS2!</b>\n\n"
        f"<b>Как это работает:</b>\n"
        f"1️⃣ Подпишись на канал @{CHANNEL_USERNAME}\n"
        f"2️⃣ Получи свою реферальную ссылку\n"
        f"3️⃣ Отправь её друзьям\n"
        f"4️⃣ Друзья подписываются по ссылке\n"
        f"5️⃣ После {REFERRALS_REQUIRED} рефералов получи скин!\n\n"
        f"💎 Скины до 10 рублей\n"
        f"⚡️ Автоматическая выдача\n"
        f"🔒 Без обмана"
    )
    
    await update.message.reply_text(
        welcome_text,
        reply_markup=reply_markup,
        parse_mode=ParseMode.HTML
    )

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать профиль пользователя"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    user_data = await db.get_user(user_id)
    
    if not user_data:
        await query.edit_message_text("❌ Пользователь не найден. Используй /start")
        return
    
    ref_count = await db.get_referral_count(user_id)
    
    profile_text = (
        f"👤 <b>Твой профиль</b>\n\n"
        f"🆔 ID: <code>{user_id}</code>\n"
        f"👥 Рефералов: {ref_count}/{REFERRALS_REQUIRED}\n"
        f"🎁 Скин получен: {'✅ Да' if user_data['skin_received'] else '❌ Нет'}\n"
        f"🔗 Trade URL: {'✅ Указан' if user_data['trade_url'] else '❌ Не указан'}\n\n"
    )
    
    if ref_count >= REFERRALS_REQUIRED and not user_data['skin_received']:
        if user_data['trade_url']:
            profile_text += "🎉 <b>Ты можешь получить скин!</b>\n\nНажми кнопку ниже 👇"
        else:
            profile_text += "⚠️ <b>Укажи Trade URL для получения скина!</b>\n\nНажми кнопку ниже 👇"
    elif ref_count < REFERRALS_REQUIRED:
        profile_text += f"📈 Осталось пригласить: {REFERRALS_REQUIRED - ref_count} друзей"
    
    keyboard = []
    
    # Добавляем кнопки в зависимости от статуса
    if ref_count >= REFERRALS_REQUIRED and not user_data['skin_received']:
        if user_data['trade_url']:
            keyboard.append([InlineKeyboardButton("🎁 Получить скин", callback_data='claim')])
        else:
            keyboard.append([InlineKeyboardButton("🔗 Указать Trade URL", callback_data='set_tradeurl')])
    
    keyboard.append([InlineKeyboardButton("🔗 Реферальная ссылка", callback_data='referral')])
    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data='back')])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        profile_text,
        reply_markup=reply_markup,
        parse_mode=ParseMode.HTML
    )

async def referral(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать реферальную ссылку"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    # Создаем уникальную пригласительную ссылку для канала
    try:
        # Создаем invite link с именем пользователя и запросом на вступление
        invite_link = await context.bot.create_chat_invite_link(
            chat_id=CHANNEL_ID,
            name=f"Реферал {user_id}",
            creates_join_request=True  # Включаем запросы на вступление
        )
        
        ref_link = invite_link.invite_link
        
        logger.info(f"Создана реферальная ссылка для {user_id}: {ref_link}")
        
    except Exception as e:
        logger.error(f"Ошибка создания invite link: {e}")
        ref_link = f"https://t.me/{CHANNEL_USERNAME}"
    
    ref_count = await db.get_referral_count(user_id)
    
    ref_text = (
        f"🔗 <b>Твоя реферальная ссылка:</b>\n\n"
        f"<code>{ref_link}</code>\n\n"
        f"👥 Приглашено: {ref_count}/{REFERRALS_REQUIRED}\n\n"
        f"📢 <b>Как это работает:</b>\n\n"
        f"1️⃣ Отправь эту ссылку друзьям\n"
        f"2️⃣ Друзья переходят по ссылке\n"
        f"3️⃣ Нажимают \"Подписаться\"\n"
        f"4️⃣ Реферал засчитывается автоматически! ✅\n\n"
        f"После {REFERRALS_REQUIRED} рефералов ты получишь скин!"
    )
    
    keyboard = [
        [InlineKeyboardButton("📊 Мой профиль", callback_data='profile')],
        [InlineKeyboardButton("🔙 Назад", callback_data='back')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        ref_text,
        reply_markup=reply_markup,
        parse_mode=ParseMode.HTML
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Помощь"""
    query = update.callback_query
    if query:
        await query.answer()
    
    help_text = (
        "❓ <b>Помощь</b>\n\n"
        "<b>Команды:</b>\n"
        "/start - Начать работу с ботом\n"
        "/profile - Твой профиль\n"
        "/referral - Реферальная ссылка\n"
        "/tradeurl - Указать Trade URL\n"
        "/claim - Получить скин\n"
        "/help - Помощь\n\n"
        "<b>Как получить Trade URL:</b>\n"
        "1. Открой Steam\n"
        "2. Инвентарь → Обмен → Кто может отправить мне предложения обмена\n"
        "3. Скопируй ссылку\n"
        "4. Отправь боту командой /tradeurl\n\n"
        "💬 Поддержка: @admin"
    )
    
    keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data='back')]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if query:
        await query.edit_message_text(
            help_text,
            reply_markup=reply_markup,
            parse_mode=ParseMode.HTML
        )
    else:
        await update.message.reply_text(
            help_text,
            reply_markup=reply_markup,
            parse_mode=ParseMode.HTML
        )

async def set_trade_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Установить Trade URL"""
    user_id = update.effective_user.id
    
    if not context.args:
        await update.message.reply_text(
            "❌ Укажи Trade URL после команды\n\n"
            "Пример:\n"
            "<code>/tradeurl https://steamcommunity.com/tradeoffer/new/?partner=123456&token=AbCdEfGh</code>",
            parse_mode=ParseMode.HTML
        )
        return
    
    trade_url = context.args[0]
    
    # Валидация Trade URL
    parsed = market.parse_trade_url(trade_url)
    if not parsed:
        await update.message.reply_text(
            "❌ Неверный формат Trade URL\n\n"
            "Правильный формат:\n"
            "<code>https://steamcommunity.com/tradeoffer/new/?partner=123456&token=AbCdEfGh</code>",
            parse_mode=ParseMode.HTML
        )
        return
    
    await db.update_trade_url(user_id, trade_url)
    
    await update.message.reply_text(
        "✅ Trade URL успешно сохранен!\n\n"
        "Теперь ты можешь получить скин, когда наберешь нужное количество рефералов."
    )

async def set_trade_url_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопки 'Указать Trade URL'"""
    query = update.callback_query
    await query.answer()
    
    help_text = (
        "🔗 <b>Как указать Trade URL:</b>\n\n"
        "<b>Шаг 1:</b> Открой Steam\n"
        "<b>Шаг 2:</b> Инвентарь → Обмен → \"Кто может отправить мне предложения обмена\"\n"
        "<b>Шаг 3:</b> Скопируй ссылку\n"
        "<b>Шаг 4:</b> Отправь боту в формате:\n\n"
        "<code>/tradeurl ТВОЯ_ССЫЛКА</code>\n\n"
        "<b>Пример:</b>\n"
        "<code>/tradeurl https://steamcommunity.com/tradeoffer/new/?partner=123456&token=AbCdEfGh</code>"
    )
    
    keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data='back')]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        help_text,
        reply_markup=reply_markup,
        parse_mode=ParseMode.HTML
    )

async def claim_skin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получить скин"""
    user_id = update.effective_user.id
    user_data = await db.get_user(user_id)
    
    if not user_data:
        await update.message.reply_text("❌ Используй /start сначала")
        return
    
    # Проверки
    if user_data['skin_received']:
        await update.message.reply_text("❌ Ты уже получил скин!")
        return
    
    ref_count = await db.get_referral_count(user_id)
    if ref_count < REFERRALS_REQUIRED:
        await update.message.reply_text(
            f"❌ Недостаточно рефералов!\n\n"
            f"У тебя: {ref_count}/{REFERRALS_REQUIRED}\n"
            f"Пригласи еще {REFERRALS_REQUIRED - ref_count} друзей"
        )
        return
    
    if not user_data['trade_url']:
        await update.message.reply_text(
            "❌ Сначала укажи Trade URL\n\n"
            "Используй команду /tradeurl"
        )
        return
    
    # Получаем дешевые скины
    await update.message.reply_text("⏳ Ищу доступные скины...")
    
    cheap_skins = await market.get_cheap_skins(limit=5)
    
    if not cheap_skins:
        await update.message.reply_text(
            "❌ К сожалению, сейчас нет доступных скинов\n"
            "Попробуй позже"
        )
        return
    
    # Покупаем первый доступный скин
    skin = cheap_skins[0]
    parsed_url = market.parse_trade_url(user_data['trade_url'])
    
    await update.message.reply_text(
        f"🎁 Покупаю скин: {skin['name']}\n"
        f"💰 Цена: {skin['price']} ₽\n\n"
        f"⏳ Подожди немного..."
    )
    
    # Покупаем скин
    custom_id = f"user_{user_id}_{int(datetime.now().timestamp())}"
    result = await market.buy_skin(
        skin['name'],
        parsed_url['partner'],
        parsed_url['token'],
        custom_id,
        skin['price']
    )
    
    if result:
        await db.mark_skin_received(user_id)
        await db.add_skin_transaction(user_id, skin['name'], skin['price_kopeks'])
        
        await update.message.reply_text(
            f"✅ <b>Скин успешно куплен!</b>\n\n"
            f"🎁 Предмет: {skin['name']}\n"
            f"💰 Цена: {skin['price']} ₽\n\n"
            f"📬 Трейд отправлен на твой Steam аккаунт\n"
            f"Проверь предложения обмена в Steam!\n\n"
            f"🎉 Спасибо за использование бота!",
            parse_mode=ParseMode.HTML
        )
    else:
        await update.message.reply_text(
            "❌ Ошибка при покупке скина\n"
            "Попробуй позже или обратись в поддержку"
        )

async def claim_skin_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопки 'Получить скин'"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    user_data = await db.get_user(user_id)
    
    if not user_data:
        await query.edit_message_text("❌ Используй /start сначала")
        return
    
    # Проверки
    if user_data['skin_received']:
        await query.edit_message_text("❌ Ты уже получил скин!")
        return
    
    ref_count = await db.get_referral_count(user_id)
    if ref_count < REFERRALS_REQUIRED:
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data='back')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            f"❌ Недостаточно рефералов!\n\n"
            f"У тебя: {ref_count}/{REFERRALS_REQUIRED}\n"
            f"Пригласи еще {REFERRALS_REQUIRED - ref_count} друзей",
            reply_markup=reply_markup
        )
        return
    
    if not user_data['trade_url']:
        keyboard = [
            [InlineKeyboardButton("🔗 Указать Trade URL", callback_data='set_tradeurl')],
            [InlineKeyboardButton("🔙 Назад", callback_data='back')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "❌ Сначала укажи Trade URL\n\n"
            "Нажми кнопку ниже 👇",
            reply_markup=reply_markup
        )
        return
    
    # Отмечаем что скин получен
    await db.mark_skin_received(user_id)
    
    keyboard = [[InlineKeyboardButton("🏠 Главное меню", callback_data='back')]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    # Выдаем инструкцию
    await query.edit_message_text(
        f"✅ <b>Поздравляем!</b>\n\n"
        f"🎁 Ты заработал право на скин стоимостью 5-10 рублей!\n\n"
        f"📋 <b>Инструкция:</b>\n"
        f"1. Перейди на сайт: https://market.csgo.com\n"
        f"2. Войди через Steam\n"
        f"3. Выбери скин от 5 до 10 рублей\n"
        f"4. Напиши админу @LankaStar с твоим Trade URL\n"
        f"5. Админ отправит тебе скин!\n\n"
        f"🔗 <b>Твой Trade URL:</b>\n"
        f"<code>{user_data['trade_url']}</code>\n\n"
        f"🎉 Спасибо за использование бота!",
        reply_markup=reply_markup,
        parse_mode=ParseMode.HTML
    )

async def back_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Кнопка назад"""
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("📊 Мой профиль", callback_data='profile')],
        [InlineKeyboardButton("🔗 Реферальная ссылка", callback_data='referral')],
        [InlineKeyboardButton("🔗 Указать Trade URL", callback_data='set_tradeurl')],
        [InlineKeyboardButton("🎁 Получить скин", callback_data='claim')],
        [InlineKeyboardButton("📢 Подписаться на канал", url=f"https://t.me/{CHANNEL_USERNAME}")],
        [InlineKeyboardButton("❓ Помощь", callback_data='help')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "🏠 <b>Главное меню</b>\n\n"
        "Выбери действие:",
        reply_markup=reply_markup,
        parse_mode=ParseMode.HTML
    )

async def register_referral(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Регистрация реферала по команде /ref"""
    user = update.effective_user
    
    if not context.args:
        await update.message.reply_text(
            "❌ Укажи ID реферера после команды\n\n"
            "Пример: <code>/ref 123456789</code>\n\n"
            "Этот ID тебе должен дать человек, который тебя пригласил.",
            parse_mode=ParseMode.HTML
        )
        return
    
    try:
        referrer_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("❌ Неверный формат ID")
        return
    
    # Проверяем что это не сам себя
    if referrer_id == user.id:
        await update.message.reply_text("❌ Нельзя указать свой собственный ID!")
        return
    
    # Проверяем существует ли пользователь
    user_data = await db.get_user(user.id)
    
    if not user_data:
        # Создаем пользователя
        await db.add_user(user.id, user.username, user.first_name, referrer_id)
    
    # Проверяем что реферал еще не засчитан
    user_data = await db.get_user(user.id)
    if user_data and user_data['referrer_id']:
        await update.message.reply_text(
            "❌ У тебя уже есть реферер! Нельзя изменить."
        )
        return
    
    # Проверяем подписку на канал
    try:
        member = await context.bot.get_chat_member(CHANNEL_ID, user.id)
        
        if member.status not in ['member', 'administrator', 'creator']:
            await update.message.reply_text(
                f"❌ Сначала подпишись на канал @{CHANNEL_USERNAME}!\n\n"
                f"После подписки используй команду снова.",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("📢 Подписаться", url=f"https://t.me/{CHANNEL_USERNAME}")
                ]])
            )
            return
    except Exception as e:
        logger.error(f"Ошибка проверки подписки: {e}")
        await update.message.reply_text(
            "❌ Не могу проверить подписку. Убедись что ты подписан на канал."
        )
        return
    
    # Проверяем существует ли реферер
    referrer_data = await db.get_user(referrer_id)
    if not referrer_data:
        await update.message.reply_text("❌ Реферер с таким ID не найден")
        return
    
    # Добавляем реферала
    success = await db.add_referral(referrer_id, user.id)
    
    if success:
        ref_count = await db.get_referral_count(referrer_id)
        
        # Уведомляем реферера
        try:
            await context.bot.send_message(
                referrer_id,
                f"🎉 <b>Новый реферал!</b>\n\n"
                f"👤 {user.first_name} (@{user.username or 'без username'}) подписался по твоей ссылке!\n\n"
                f"👥 Всего рефералов: {ref_count}/{REFERRALS_REQUIRED}\n"
                f"{'🎁 Ты можешь получить скин! Используй /claim' if ref_count >= REFERRALS_REQUIRED else f'📈 Осталось: {REFERRALS_REQUIRED - ref_count}'}",
                parse_mode=ParseMode.HTML
            )
        except Exception as e:
            logger.error(f"Ошибка отправки уведомления: {e}")
        
        # Уведомляем нового пользователя
        await update.message.reply_text(
            f"✅ <b>Отлично!</b>\n\n"
            f"Реферал засчитан для пользователя {referrer_data['first_name']}!\n"
            f"Теперь ты тоже можешь приглашать друзей и получать скины.\n\n"
            f"Используй /start чтобы начать.",
            parse_mode=ParseMode.HTML
        )
    else:
        await update.message.reply_text(
            "❌ Реферал уже был засчитан ранее"
        )

async def handle_chat_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик новых участников канала"""
    try:
        # Получаем информацию о новом участнике
        chat_member_update = update.chat_member
        
        if not chat_member_update:
            return
        
        # Проверяем что это наш канал
        if str(chat_member_update.chat.id) != str(CHANNEL_ID).replace('@', ''):
            return
        
        new_member = chat_member_update.new_chat_member
        old_member = chat_member_update.old_chat_member
        user = chat_member_update.from_user
        
        # Проверяем что пользователь подписался (не был участником, стал участником)
        if old_member.status in ['left', 'kicked'] and new_member.status in ['member', 'administrator', 'creator']:
            # Пользователь подписался!
            logger.info(f"Новый участник канала: {user.id} ({user.first_name})")
            
            # Получаем invite link через который подписался
            invite_link = chat_member_update.invite_link
            
            if invite_link and invite_link.name:
                # Извлекаем ID реферера из имени ссылки
                # Формат: "Реферал 123456789"
                try:
                    referrer_id = int(invite_link.name.split()[-1])
                    
                    # Проверяем что пользователь еще не зарегистрирован
                    user_data = await db.get_user(user.id)
                    
                    if not user_data:
                        # Регистрируем нового пользователя
                        await db.add_user(user.id, user.username, user.first_name, referrer_id)
                    
                    # Добавляем реферала
                    success = await db.add_referral(referrer_id, user.id)
                    
                    if success:
                        ref_count = await db.get_referral_count(referrer_id)
                        
                        # Уведомляем реферера
                        await context.bot.send_message(
                            referrer_id,
                            f"🎉 <b>Новый реферал!</b>\n\n"
                            f"👤 {user.first_name} (@{user.username or 'без username'}) подписался по твоей ссылке!\n\n"
                            f"👥 Всего рефералов: {ref_count}/{REFERRALS_REQUIRED}\n"
                            f"{'🎁 Ты можешь получить скин! Используй /claim' if ref_count >= REFERRALS_REQUIRED else f'📈 Осталось: {REFERRALS_REQUIRED - ref_count}'}",
                            parse_mode=ParseMode.HTML
                        )
                        
                        logger.info(f"Реферал засчитан: {user.id} -> {referrer_id}")
                        
                except Exception as e:
                    logger.error(f"Ошибка обработки реферала: {e}")
                    
    except Exception as e:
        logger.error(f"Ошибка в handle_chat_member: {e}")

async def handle_chat_join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик запросов на вступление в канал"""
    try:
        join_request = update.chat_join_request
        
        if not join_request:
            return
        
        # Проверяем что это наш канал
        if str(join_request.chat.id) != str(CHANNEL_ID).replace('@', ''):
            return
        
        user = join_request.from_user
        invite_link = join_request.invite_link
        
        logger.info(f"Запрос на вступление от: {user.id} ({user.first_name})")
        
        # Автоматически одобряем запрос
        await context.bot.approve_chat_join_request(
            chat_id=join_request.chat.id,
            user_id=user.id
        )
        
        logger.info(f"Запрос одобрен для: {user.id}")
        
        # Обрабатываем реферала
        if invite_link and invite_link.name:
            try:
                # Извлекаем ID реферера из имени ссылки
                referrer_id = int(invite_link.name.split()[-1])
                
                # Проверяем что пользователь еще не зарегистрирован
                user_data = await db.get_user(user.id)
                
                if not user_data:
                    # Регистрируем нового пользователя
                    await db.add_user(user.id, user.username, user.first_name, referrer_id)
                
                # Добавляем реферала
                success = await db.add_referral(referrer_id, user.id)
                
                if success:
                    ref_count = await db.get_referral_count(referrer_id)
                    
                    # Уведомляем реферера
                    await context.bot.send_message(
                        referrer_id,
                        f"🎉 <b>Новый реферал!</b>\n\n"
                        f"👤 {user.first_name} (@{user.username or 'без username'}) подписался по твоей ссылке!\n\n"
                        f"👥 Всего рефералов: {ref_count}/{REFERRALS_REQUIRED}\n"
                        f"{'🎁 Ты можешь получить скин! Используй /claim' if ref_count >= REFERRALS_REQUIRED else f'📈 Осталось: {REFERRALS_REQUIRED - ref_count}'}",
                        parse_mode=ParseMode.HTML
                    )
                    
                    logger.info(f"Реферал засчитан: {user.id} -> {referrer_id}")
                    
            except Exception as e:
                logger.error(f"Ошибка обработки реферала: {e}")
                
    except Exception as e:
        logger.error(f"Ошибка в handle_chat_join_request: {e}")

async def test_api_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Тестирование API market.csgo.com"""
    user_id = update.effective_user.id
    
    # Только для админа
    if user_id != 733295336:
        return
    
    await update.message.reply_text("⏳ Проверяю API...")
    
    result = await market.test_api()
    
    message = "🔍 <b>Результаты проверки API:</b>\n\n"
    message += f"💰 Баланс: {result['balance']} RUB\n\n"
    
    if result['cheap_skins']:
        message += f"🎁 Найдено скинов (5-10 RUB): {len(result['cheap_skins'])}\n\n"
        for i, skin in enumerate(result['cheap_skins'][:3], 1):
            message += f"{i}. {skin['name']}\n   💵 {skin['price']} RUB\n\n"
    else:
        message += "❌ Скины в диапазоне 5-10 RUB не найдены\n"
    
    await update.message.reply_text(message, parse_mode=ParseMode.HTML)
