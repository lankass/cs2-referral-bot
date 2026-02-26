import logging
import random
from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, ChatJoinRequest, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto, InputMediaVideo
from aiogram.filters import Command, CommandStart
from aiogram.enums import ParseMode
from database.db import Database
from bot.lis_skins_api import LisSkinsAPI
from bot.text_rewriter import text_rewriter
from bot.steam_linker import steam_linker
from config.settings import CHANNEL_ID, CHANNEL_USERNAME, REFERRALS_REQUIRED, LIS_SKINS_API_KEY
import re
import asyncio

logger = logging.getLogger(__name__)

# Создаем роутер
router = Router()

db = Database()
lis_api = LisSkinsAPI(LIS_SKINS_API_KEY)

# Хранилище для медиагрупп
media_groups = {}  # {media_group_id: [messages]}


def clean_text(text: str) -> str:
    """Очистка текста от ссылок, многоточий и мусора"""
    if not text:
        return text
    
    # Убираем "Читать дальше", "Подробнее" и т.д.
    text = re.sub(r'(Читать дальше|Подробнее|Читать полностью|Read more).*', '', text, flags=re.IGNORECASE)
    
    # Убираем ссылки на источники
    text = re.sub(r'(Источник|Source|Via):?\s*https?://\S+', '', text, flags=re.IGNORECASE)
    text = re.sub(r'(Источник|Source|Via):?\s*@\w+', '', text, flags=re.IGNORECASE)
    
    # Убираем просто ссылки в конце текста
    text = re.sub(r'\n+https?://\S+$', '', text)
    
    # Убираем многоточия в конце (обрезанный текст)
    text = re.sub(r'\.{2,}$', '', text)
    text = re.sub(r'\s*…+\s*$', '', text)
    
    # Убираем лишние переносы строк
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Убираем пробелы в конце
    text = text.strip()
    
    return text

@router.message(CommandStart())
async def start(message: Message):
    """Обработчик команды /start"""
    user = message.from_user
    
    # Логируем информацию о сообщении для отладки
    if message.forward_from_chat:
        logger.info(f"Переслано из чата: ID={message.forward_from_chat.id}, Title={message.forward_from_chat.title}")
        await message.answer(
            f"ID канала: <code>{message.forward_from_chat.id}</code>\n"
            f"Название: {message.forward_from_chat.title}",
            parse_mode=ParseMode.HTML
        )
        return
    
    # Проверяем существует ли пользователь
    user_exists = await db.get_user(user.id)
    
    if not user_exists:
        # Новый пользователь - просто регистрируем
        await db.add_user(user.id, user.username, user.first_name, None)
    
    # Приветственное сообщение
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="� Мой профиль", callback_data='profile')],
        [InlineKeyboardButton(text="� Реферальная ссылка", callback_data='referral')],
        [InlineKeyboardButton(text="🔗 Указать Trade URL", callback_data='set_tradeurl')],
        [InlineKeyboardButton(text="🎁 Получить скин", callback_data='claim')],
        [InlineKeyboardButton(text="📢 Подписаться на канал", url=f"https://t.me/{CHANNEL_USERNAME}")],
        [InlineKeyboardButton(text="❓ Помощь", callback_data='help')]
    ])
    
    welcome_text = (
        f"Йоу, {user.first_name}! 👋\n\n"
        f"🎁 <b>БЕСПЛАТНЫЕ СКИНЫ CS2!</b>\n\n"
        f"<b>📋 Как получить скин:</b>\n\n"
        f"<b>Шаг 1:</b> Подпишись на канал @{CHANNEL_USERNAME}\n"
        f"(Без подписки бот не работает)\n\n"
        f"<b>Шаг 2:</b> Получи свою реферальную ссылку\n"
        f"Жми кнопку \"🔗 Реферальная ссылка\" ниже\n\n"
        f"<b>Шаг 3:</b> Отправь ссылку друзьям\n"
        f"В ВК, Discord, Telegram - куда угодно\n\n"
        f"<b>Шаг 4:</b> Они переходят по ссылке\n"
        f"Подписываются на канал → тебе засчитывается реферал\n\n"
        f"<b>Шаг 5:</b> Набрал {REFERRALS_REQUIRED} рефералов?\n"
        f"Укажи Trade URL и забирай скин! 🎯\n\n"
        f"💎 <b>Что важно знать:</b>\n"
        f"• Каждые {REFERRALS_REQUIRED} рефералов = 1 скин (бесконечно!)\n"
        f"• Все автоматически, без обмана\n"
        f"• Trade URL нужен для отправки скина\n\n"
        f"<b>Где взять Trade URL:</b>\n"
        f"Steam → Инвентарь → Обмен → \"Кто может отправить мне предложения обмена\" → Скопируй ссылку\n\n"
        f"Го фармить скины! 🚀"
    )
    
    await message.answer(
        welcome_text,
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )

@router.callback_query(F.data == 'profile')
async def profile(callback: CallbackQuery):
    """Показать профиль пользователя"""
    await callback.answer()
    
    user_id = callback.from_user.id
    user_data = await db.get_user(user_id)
    
    if not user_data:
        await callback.message.edit_text("❌ Пользователь не найден. Используй /start")
        return
    
    ref_count = await db.get_referral_count(user_id)
    available_skins = await db.get_available_skins_count(user_id)
    skins_claimed = user_data['skins_claimed']
    
    profile_text = (
        f"👤 <b>Твоя статистика</b>\n\n"
        f"🆔 ID: <code>{user_id}</code>\n"
        f"👥 Рефералов: {ref_count}\n"
        f"🎁 Скинов получено: {skins_claimed}\n"
        f"🎯 Доступно скинов: {available_skins}\n"
        f"🔗 Trade URL: {'✅ Есть' if user_data['trade_url'] else '❌ Нету'}\n\n"
    )
    
    if available_skins > 0:
        if user_data['trade_url']:
            profile_text += f"🎉 <b>КРАСАВА! Можешь забрать {available_skins} {'скин' if available_skins == 1 else 'скина'}!</b>\n\nЖми кнопку ниже 👇"
        else:
            profile_text += "⚠️ <b>Эй, укажи Trade URL!</b>\n\nБез него никак, жми кнопку 👇"
    else:
        refs_needed = 5 - (ref_count % 5)
        profile_text += f"📈 Еще {refs_needed} {'друг' if refs_needed == 1 else 'друзей'} до следующего скина! 💪"
    
    keyboard = []
    
    # Добавляем кнопки в зависимости от статуса
    if available_skins > 0:
        if user_data['trade_url']:
            keyboard.append([InlineKeyboardButton(text="🎁 Получить скин", callback_data='claim')])
        else:
            keyboard.append([InlineKeyboardButton(text="🔗 Указать Trade URL", callback_data='set_tradeurl')])
    
    keyboard.append([InlineKeyboardButton(text="🔗 Реферальная ссылка", callback_data='referral')])
    keyboard.append([InlineKeyboardButton(text="🔙 Назад", callback_data='back')])
    
    reply_markup = InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    await callback.message.edit_text(
        profile_text,
        reply_markup=reply_markup,
        parse_mode=ParseMode.HTML
    )

@router.callback_query(F.data == 'referral')
async def referral(callback: CallbackQuery):
    """Показать реферальную ссылку"""
    await callback.answer()
    
    user_id = callback.from_user.id
    bot = callback.bot
    
    # Создаем реферальную ссылку через бота
    bot_info = await bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start=ref_{user_id}"
    logger.info(f"Создана реферальная ссылка для {user_id}: {ref_link}")
    
    ref_count = await db.get_referral_count(user_id)
    user_data = await db.get_user(user_id)
    skins_claimed = user_data['skins_claimed']
    refs_to_next_skin = 5 - (ref_count % 5)
    
    ref_text = (
        f"🔗 <b>Твоя магическая ссылка:</b>\n\n"
        f"<code>{ref_link}</code>\n\n"
        f"👥 Притащил: {ref_count}\n"
        f"🎁 Скинов получено: {skins_claimed}\n"
        f"📊 До следующего скина: {refs_to_next_skin} {'чел' if refs_to_next_skin == 1 else 'челов'}\n\n"
        f"📢 <b>Инструкция для чайников:</b>\n\n"
        f"1️⃣ Кидай ссылку всем подряд\n"
        f"2️⃣ Они переходят в бота\n"
        f"3️⃣ Подписываются на канал\n"
        f"4️⃣ Бот сам все считает ✅\n"
        f"5️⃣ Каждые 5 рефералов = 1 скин!\n\n"
        f"💎 <b>Бесконечная халява!</b> Приглашай сколько хочешь! 🚀"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Мой профиль", callback_data='profile')],
        [InlineKeyboardButton(text="🔙 Назад", callback_data='back')]
    ])
    
    await callback.message.edit_text(
        ref_text,
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )

@router.callback_query(F.data == 'help')
async def help_command(callback: CallbackQuery):
    """Помощь"""
    await callback.answer()
    
    help_text = (
        "❓ <b>Шпаргалка по боту</b>\n\n"
        "<b>Команды (если кнопки не катят):</b>\n"
        "/start - Запустить бота\n"
        "/profile - Глянуть статистику\n"
        "/referral - Взять реф-ссылку\n"
        "/tradeurl - Указать Trade URL\n"
        "/claim - Забрать скин\n"
        "/help - Эта штука\n\n"
        "<b>Где взять Trade URL:</b>\n"
        "1. Заходи в Steam\n"
        "2. Инвентарь → Обмен → \"Кто может отправить мне предложения обмена\"\n"
        "3. Копируй ссылку\n"
        "4. Кидай боту: /tradeurl ТВОЯ_ССЫЛКА\n\n"
        "💬 Есть вопросы? Пиши @LankaStar"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data='back')]
    ])
    
    await callback.message.edit_text(
        help_text,
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )

@router.message(Command('tradeurl'))
async def set_trade_url(message: Message):
    """Установить Trade URL"""
    user_id = message.from_user.id
    
    # Получаем аргументы команды
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        await message.answer(
            "❌ Эй, а где ссылка?\n\n"
            "Пиши так:\n"
            "<code>/tradeurl https://steamcommunity.com/tradeoffer/new/?partner=123456&token=AbCdEfGh</code>",
            parse_mode=ParseMode.HTML
        )
        return
    
    trade_url = args[1]
    
    # Валидация Trade URL
    if not ('partner=' in trade_url and 'token=' in trade_url):
        await message.answer(
            "❌ Чет не то, проверь ссылку!\n\n"
            "Должно быть так:\n"
            "<code>https://steamcommunity.com/tradeoffer/new/?partner=123456&token=AbCdEfGh</code>",
            parse_mode=ParseMode.HTML
        )
        return
    
    await db.update_trade_url(user_id, trade_url)
    
    await message.answer(
        "✅ Красава, сохранил!\n\n"
        "Теперь как наберешь рефералов - сразу сможешь забрать скин 🎁"
    )

@router.callback_query(F.data == 'set_tradeurl')
async def set_trade_url_button(callback: CallbackQuery):
    """Обработчик кнопки 'Указать Trade URL'"""
    await callback.answer()
    
    help_text = (
        "🔗 <b>Как добавить Trade URL:</b>\n\n"
        "<b>Шаг 1:</b> Открывай Steam\n"
        "<b>Шаг 2:</b> Инвентарь → Обмен → \"Кто может отправить мне предложения обмена\"\n"
        "<b>Шаг 3:</b> Копируй ссылку\n"
        "<b>Шаг 4:</b> Пиши боту:\n\n"
        "<code>/tradeurl ТВОЯ_ССЫЛКА</code>\n\n"
        "<b>Пример (не копируй это!):</b>\n"
        "<code>/tradeurl https://steamcommunity.com/tradeoffer/new/?partner=123456&token=AbCdEfGh</code>\n\n"
        "Легко же! 😎"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data='back')]
    ])
    
    await callback.message.edit_text(
        help_text,
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )

@router.message(Command('claim'))
async def claim_skin(message: Message):
    """Получить скин"""
    user_id = message.from_user.id
    user_data = await db.get_user(user_id)
    
    if not user_data:
        await message.answer("❌ Используй /start сначала")
        return
    
    # Проверяем сколько скинов доступно
    available_skins = await db.get_available_skins_count(user_id)
    
    if available_skins == 0:
        ref_count = await db.get_referral_count(user_id)
        refs_needed = 5 - (ref_count % 5)
        await message.answer(
            f"❌ Рановато!\n\n"
            f"У тебя: {ref_count} рефералов\n"
            f"Зови еще {refs_needed} {'чела' if refs_needed == 1 else 'челов'} 💪"
        )
        return
    
    if not user_data['trade_url']:
        await message.answer(
            "❌ Стоп! Сначала Trade URL укажи\n\n"
            "Пиши: /tradeurl ТВОЯ_ССЫЛКА"
        )
        return
    
    # Парсим Trade URL
    try:
        partner = user_data['trade_url'].split('partner=')[1].split('&')[0]
        token = user_data['trade_url'].split('token=')[1].split('&')[0]
    except:
        await message.answer(
            "❌ Твой Trade URL битый, обнови его:\n"
            "/tradeurl ТВОЯ_ССЫЛКА"
        )
        return
    
    # Генерируем случайную цену от 5 до 10 рублей (в USD)
    # 5 рублей ≈ 0.05 USD, 10 рублей ≈ 0.10 USD
    min_price_usd = round(random.uniform(0.05, 0.10), 2)
    max_price_usd = min_price_usd + 0.02  # Небольшой диапазон
    
    await message.answer(
        f"⏳ Ищу скин за ${min_price_usd}-${max_price_usd}...\n"
        f"Подожди немного..."
    )
    
    # Ищем доступные скины
    try:
        skins = await lis_api.get_cheap_skins(
            game='csgo',
            limit=20,
            min_price=min_price_usd,
            max_price=max_price_usd
        )
        
        if not skins:
            # Пробуем расширить диапазон
            skins = await lis_api.get_cheap_skins(
                game='csgo',
                limit=20,
                min_price=0.05,
                max_price=0.15
            )
        
        if not skins:
            await message.answer(
                "❌ К сожалению, сейчас нет доступных скинов в нужном диапазоне\n"
                "Попробуй через пару минут"
            )
            return
        
        # Выбираем случайный скин
        skin = random.choice(skins)
        
        await message.answer(
            f"🎁 Покупаю скин: {skin['name']}\n"
            f"💰 Цена: ${skin['price']}\n\n"
            f"⏳ Подожди немного..."
        )
        
        # Покупаем скин
        custom_id = f"user_{user_id}_{int(datetime.now().timestamp())}"
        purchase = await lis_api.buy_skins(
            skin_ids=[skin['id']],
            partner=partner,
            token=token,
            max_price=skin['price'] + 0.01,
            custom_id=custom_id,
            skip_unavailable=True
        )
        
        if purchase and purchase.get('purchase_id'):
            # Отмечаем что скин получен
            await db.mark_skin_received(user_id)
            
            # Сохраняем транзакцию (цена в копейках)
            price_rub = int(skin['price'] * 100)  # USD в копейки (примерно)
            await db.add_skin_transaction(
                user_id, 
                skin['name'], 
                price_rub,
                str(purchase['purchase_id'])
            )
            
            # Получаем статус скина
            skin_status = purchase['skins'][0] if purchase.get('skins') else {}
            status_text = skin_status.get('status', 'processing')
            
            success_msg = (
                f"✅ <b>КРАСАВА! Скин куплен!</b>\n\n"
                f"🎁 Предмет: {skin['name']}\n"
                f"💰 Цена: ${skin['price']}\n"
                f"📦 Статус: {status_text}\n\n"
            )
            
            if status_text == 'processing':
                success_msg += (
                    f"📬 Трейд отправляется на твой Steam!\n"
                    f"Проверь предложения обмена через пару минут\n\n"
                )
            elif status_text == 'wait_unlock':
                unlock_date = skin_status.get('unlock_at', 'скоро')
                success_msg += (
                    f"🔒 Скин в холде до: {unlock_date}\n"
                    f"После разблокировки автоматически отправится тебе\n\n"
                )
            
            success_msg += (
                f"🎉 Спасибо за использование бота!\n"
                f"💬 Есть вопросы? Пиши @LankaStar"
            )
            
            await message.answer(success_msg, parse_mode=ParseMode.HTML)
            
            logger.info(f"Скин успешно куплен для {user_id}: {skin['name']} (${skin['price']})")
            
        else:
            await message.answer(
                "❌ Ошибка при покупке скина\n"
                "Возможно скин уже купили. Попробуй еще раз через минуту"
            )
            logger.error(f"Ошибка покупки скина для {user_id}: {purchase}")
            
    except Exception as e:
        logger.error(f"Ошибка в claim_skin: {e}")
        await message.answer(
            "❌ Произошла ошибка при покупке\n"
            "Попробуй позже или обратись в поддержку @LankaStar"
        )

@router.callback_query(F.data == 'claim')
async def claim_skin_button(callback: CallbackQuery):
    """Обработчик кнопки 'Получить скин'"""
    await callback.answer()
    
    user_id = callback.from_user.id
    user_data = await db.get_user(user_id)
    
    if not user_data:
        await callback.message.edit_text("❌ Используй /start сначала")
        return
    
    # Проверяем сколько скинов доступно
    available_skins = await db.get_available_skins_count(user_id)
    
    if available_skins == 0:
        ref_count = await db.get_referral_count(user_id)
        refs_needed = 5 - (ref_count % 5)
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад", callback_data='back')]
        ])
        
        await callback.message.edit_text(
            f"❌ Рановато, бро!\n\n"
            f"У тебя: {ref_count} рефералов\n"
            f"Зови еще {refs_needed} {'чела' if refs_needed == 1 else 'челов'} 💪",
            reply_markup=keyboard
        )
        return
    
    if not user_data['trade_url']:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔗 Указать Trade URL", callback_data='set_tradeurl')],
            [InlineKeyboardButton(text="🔙 Назад", callback_data='back')]
        ])
        
        await callback.message.edit_text(
            "❌ Стоп! Сначала Trade URL укажи\n\n"
            "Жми кнопку 👇",
            reply_markup=keyboard
        )
        return
    
    # Парсим Trade URL
    try:
        partner = user_data['trade_url'].split('partner=')[1].split('&')[0]
        token = user_data['trade_url'].split('token=')[1].split('&')[0]
    except:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔗 Обновить Trade URL", callback_data='set_tradeurl')],
            [InlineKeyboardButton(text="🔙 Назад", callback_data='back')]
        ])
        
        await callback.message.edit_text(
            "❌ Твой Trade URL битый, обнови его",
            reply_markup=keyboard
        )
        return
    
    # Генерируем случайную цену от 5 до 10 рублей (в USD)
    min_price_usd = round(random.uniform(0.05, 0.10), 2)
    max_price_usd = min_price_usd + 0.02
    
    await callback.message.edit_text(
        f"⏳ Ищу скин за ${min_price_usd}-${max_price_usd}...\n"
        f"Подожди немного..."
    )
    
    # Ищем доступные скины
    try:
        skins = await lis_api.get_cheap_skins(
            game='csgo',
            limit=20,
            min_price=min_price_usd,
            max_price=max_price_usd
        )
        
        if not skins:
            # Пробуем расширить диапазон
            skins = await lis_api.get_cheap_skins(
                game='csgo',
                limit=20,
                min_price=0.05,
                max_price=0.15
            )
        
        if not skins:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Попробовать снова", callback_data='claim')],
                [InlineKeyboardButton(text="🔙 Назад", callback_data='back')]
            ])
            
            await callback.message.edit_text(
                "❌ К сожалению, сейчас нет доступных скинов\n"
                "Попробуй через пару минут",
                reply_markup=keyboard
            )
            return
        
        # Выбираем случайный скин
        skin = random.choice(skins)
        
        await callback.message.edit_text(
            f"🎁 Покупаю скин: {skin['name']}\n"
            f"💰 Цена: ${skin['price']}\n\n"
            f"⏳ Подожди немного..."
        )
        
        # Покупаем скин
        custom_id = f"user_{user_id}_{int(datetime.now().timestamp())}"
        purchase = await lis_api.buy_skins(
            skin_ids=[skin['id']],
            partner=partner,
            token=token,
            max_price=skin['price'] + 0.01,
            custom_id=custom_id,
            skip_unavailable=True
        )
        
        if purchase and purchase.get('purchase_id'):
            # Отмечаем что скин получен
            await db.mark_skin_received(user_id)
            
            # Сохраняем транзакцию
            price_rub = int(skin['price'] * 100)
            await db.add_skin_transaction(
                user_id, 
                skin['name'], 
                price_rub,
                str(purchase['purchase_id'])
            )
            
            # Получаем статус скина
            skin_status = purchase['skins'][0] if purchase.get('skins') else {}
            status_text = skin_status.get('status', 'processing')
            
            success_msg = (
                f"✅ <b>КРАСАВА! Скин куплен!</b>\n\n"
                f"🎁 Предмет: {skin['name']}\n"
                f"💰 Цена: ${skin['price']}\n"
                f"📦 Статус: {status_text}\n\n"
            )
            
            if status_text == 'processing':
                success_msg += (
                    f"📬 Трейд отправляется на твой Steam!\n"
                    f"Проверь предложения обмена через пару минут\n\n"
                )
            elif status_text == 'wait_unlock':
                success_msg += (
                    f"🔒 Скин в холде, после разблокировки\n"
                    f"автоматически отправится тебе\n\n"
                )
            
            success_msg += (
                f"🎉 Спасибо за использование бота!\n"
                f"💬 Есть вопросы? Пиши @LankaStar"
            )
            
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🏠 Главное меню", callback_data='back')]
            ])
            
            await callback.message.edit_text(success_msg, reply_markup=keyboard, parse_mode=ParseMode.HTML)
            
            logger.info(f"Скин успешно куплен для {user_id}: {skin['name']} (${skin['price']})")
            
        else:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Попробовать снова", callback_data='claim')],
                [InlineKeyboardButton(text="🔙 Назад", callback_data='back')]
            ])
            
            await callback.message.edit_text(
                "❌ Ошибка при покупке скина\n"
                "Возможно скин уже купили. Попробуй еще раз",
                reply_markup=keyboard
            )
            logger.error(f"Ошибка покупки скина для {user_id}: {purchase}")
            
    except Exception as e:
        logger.error(f"Ошибка в claim_skin_button: {e}")
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Попробовать снова", callback_data='claim')],
            [InlineKeyboardButton(text="🔙 Назад", callback_data='back')]
        ])
        
        await callback.message.edit_text(
            "❌ Произошла ошибка при покупке\n"
            "Попробуй позже или обратись в поддержку @LankaStar",
            reply_markup=keyboard
        )

@router.callback_query(F.data == 'back')
async def back_button(callback: CallbackQuery):
    """Кнопка назад"""
    await callback.answer()
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Мой профиль", callback_data='profile')],
        [InlineKeyboardButton(text="🔗 Реферальная ссылка", callback_data='referral')],
        [InlineKeyboardButton(text="🔗 Указать Trade URL", callback_data='set_tradeurl')],
        [InlineKeyboardButton(text="🎁 Получить скин", callback_data='claim')],
        [InlineKeyboardButton(text="📢 Подписаться на канал", url=f"https://t.me/{CHANNEL_USERNAME}")],
        [InlineKeyboardButton(text="❓ Помощь", callback_data='help')]
    ])
    
    await callback.message.edit_text(
        "🏠 <b>Главное меню</b>\n\n"
        "Выбери действие:",
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )

# СТАРЫЙ ОБРАБОТЧИК - НЕ ИСПОЛЬЗУЕТСЯ
# @router.chat_join_request()
async def handle_chat_join_request(chat_join_request: ChatJoinRequest):
    """Обработчик запросов на вступление в канал"""
    try:
        # Проверяем что это наш канал
        if str(chat_join_request.chat.id) != str(CHANNEL_ID).replace('@', ''):
            return
        
        user = chat_join_request.from_user
        invite_link = chat_join_request.invite_link
        bot = chat_join_request.bot
        
        logger.info(f"Запрос на вступление от: {user.id} ({user.first_name})")
        
        # Автоматически одобряем запрос
        await bot.approve_chat_join_request(
            chat_id=chat_join_request.chat.id,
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
                    await bot.send_message(
                        referrer_id,
                        f"🎉 <b>ГОУ! Новый реферал!</b>\n\n"
                        f"👤 {user.first_name} (@{user.username or 'без username'}) зашел по твоей ссылке!\n\n"
                        f"� Всего рефералов: {ref_count}/{REFERRALS_REQUIRED}\n"
                        f"{'🎁 КРАСАВА! Можешь забрать скин! Жми /claim' if ref_count >= REFERRALS_REQUIRED else f'📈 Еще чуть-чуть: {REFERRALS_REQUIRED - ref_count} 💪'}",
                        parse_mode=ParseMode.HTML
                    )
                    
                    logger.info(f"Реферал засчитан: {user.id} -> {referrer_id}")
                    
            except Exception as e:
                logger.error(f"Ошибка обработки реферала: {e}")
                
    except Exception as e:
        logger.error(f"Ошибка в handle_chat_join_request: {e}")

@router.message(Command('test_api'))
async def test_api_command(message: Message):
    """Тестирование API market.csgo.com"""
    user_id = message.from_user.id
    
    # Только для админа
    if user_id != 733295336:
        return
    
    await message.answer("⏳ Проверяю LIS-SKINS API...")
    
    try:
        # Проверяем баланс
        balance = await lis_api.get_balance()
        
        # Получаем дешевые скины
        skins = await lis_api.get_cheap_skins(limit=5, min_price=0.05, max_price=0.15)
        
        msg = "🔍 <b>Результаты проверки LIS-SKINS API:</b>\n\n"
        msg += f"💰 Баланс: ${balance}\n\n"
        
        if skins:
            msg += f"🎁 Найдено скинов: {len(skins)}\n\n"
            for i, skin in enumerate(skins[:5], 1):
                unlock_status = "🔓" if not skin.get('unlock_at') else "🔒"
                msg += f"{i}. {unlock_status} {skin['name']}\n"
                msg += f"   💵 ${skin['price']} (ID: {skin['id']})\n\n"
        else:
            msg += "❌ Скины не найдены\n"
        
        await message.answer(msg, parse_mode=ParseMode.HTML)
        
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}", parse_mode=ParseMode.HTML)
        logger.error(f"Ошибка в test_api: {e}")


# ===== НОВАЯ РЕФЕРАЛЬНАЯ СИСТЕМА =====

@router.callback_query(F.data == 'check_subscription')
async def check_subscription(callback: CallbackQuery):
    """Проверка подписки на канал"""
    await callback.answer()
    
    user_id = callback.from_user.id
    bot = callback.bot
    
    # Проверяем подписку
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        is_subscribed = member.status in ['member', 'administrator', 'creator']
    except:
        is_subscribed = False
    
    if not is_subscribed:
        # Все еще не подписан
        await callback.message.edit_text(
            "❌ Эй, ты еще не подписался!\n\n"
            "Подпишись на канал и жми \"Проверить подписку\" снова 👇",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📢 Подписаться на канал", url=f"https://t.me/{CHANNEL_USERNAME}")],
                [InlineKeyboardButton(text="✅ Проверить подписку", callback_data='check_subscription')]
            ]),
            parse_mode=ParseMode.HTML
        )
        return
    
    # Подписан! Проверяем реферера
    user_data = await db.get_user(user_id)
    referrer_id = user_data['referrer_id'] if user_data else None
    
    if referrer_id:
        # Засчитываем реферала
        success = await db.add_referral(referrer_id, user_id)
        if success:
            ref_count = await db.get_referral_count(referrer_id)
            available_skins = await db.get_available_skins_count(referrer_id)
            refs_to_next = 5 - (ref_count % 5)
            
            # Уведомляем реферера
            try:
                notify_text = (
                    f"🎉 <b>ГОУ! Новый реферал!</b>\n\n"
                    f"👤 {callback.from_user.first_name} (@{callback.from_user.username or 'без username'}) подписался по твоей ссылке!\n\n"
                    f"👥 Всего рефералов: {ref_count}\n"
                )
                
                if available_skins > 0:
                    notify_text += f"🎁 <b>КРАСАВА! Можешь забрать {available_skins} {'скин' if available_skins == 1 else 'скина'}!</b> Жми /claim"
                else:
                    notify_text += f"📈 Еще {refs_to_next} {'чел' if refs_to_next == 1 else 'челов'} до следующего скина! 💪"
                
                await bot.send_message(
                    referrer_id,
                    notify_text,
                    parse_mode=ParseMode.HTML
                )
                logger.info(f"Реферал засчитан: {user_id} -> {referrer_id}")
            except Exception as e:
                logger.error(f"Ошибка отправки уведомления рефереру: {e}")
    
    # Показываем главное меню
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Мой профиль", callback_data='profile')],
        [InlineKeyboardButton(text="🔗 Реферальная ссылка", callback_data='referral')],
        [InlineKeyboardButton(text="🔗 Указать Trade URL", callback_data='set_tradeurl')],
        [InlineKeyboardButton(text="🎁 Получить скин", callback_data='claim')],
        [InlineKeyboardButton(text="❓ Помощь", callback_data='help')]
    ])
    
    await callback.message.edit_text(
        f"✅ <b>Отлично, {callback.from_user.first_name}!</b>\n\n"
        f"Теперь ты можешь пользоваться ботом!\n\n"
        f"Хватай свою реферальную ссылку и зови друзей 🚀",
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML
    )


# Команды для меню бота

@router.message(Command('profile'))
async def profile_command(message: Message):
    """Команда /profile"""
    user_id = message.from_user.id
    user_data = await db.get_user(user_id)
    
    if not user_data:
        await message.answer("❌ Пользователь не найден. Используй /start")
        return
    
    ref_count = await db.get_referral_count(user_id)
    available_skins = await db.get_available_skins_count(user_id)
    skins_claimed = user_data['skins_claimed']
    
    profile_text = (
        f"👤 <b>Твоя статистика</b>\n\n"
        f"🆔 ID: <code>{user_id}</code>\n"
        f"👥 Рефералов: {ref_count}\n"
        f"🎁 Скинов получено: {skins_claimed}\n"
        f"🎯 Доступно скинов: {available_skins}\n"
        f"🔗 Trade URL: {'✅ Есть' if user_data['trade_url'] else '❌ Нету'}\n\n"
    )
    
    if available_skins > 0:
        if user_data['trade_url']:
            profile_text += f"🎉 <b>КРАСАВА! Можешь забрать {available_skins} {'скин' if available_skins == 1 else 'скина'}!</b>\n\nЖми /claim"
        else:
            profile_text += "⚠️ <b>Эй, укажи Trade URL!</b>\n\nЖми /tradeurl"
    else:
        refs_needed = 5 - (ref_count % 5)
        profile_text += f"📈 Еще {refs_needed} {'друг' if refs_needed == 1 else 'друзей'} до следующего скина! 💪"
    
    await message.answer(profile_text, parse_mode=ParseMode.HTML)


@router.message(Command('referral'))
async def referral_command(message: Message):
    """Команда /referral"""
    user_id = message.from_user.id
    bot = message.bot
    bot_info = await bot.get_me()
    
    # Создаем реферальную ссылку через бота
    ref_link = f"https://t.me/{bot_info.username}?start=ref_{user_id}"
    
    ref_count = await db.get_referral_count(user_id)
    user_data = await db.get_user(user_id)
    skins_claimed = user_data['skins_claimed']
    refs_to_next_skin = 5 - (ref_count % 5)
    
    ref_text = (
        f"🔗 <b>Твоя магическая ссылка:</b>\n\n"
        f"<code>{ref_link}</code>\n\n"
        f"👥 Притащил: {ref_count}\n"
        f"🎁 Скинов получено: {skins_claimed}\n"
        f"📊 До следующего скина: {refs_to_next_skin} {'чел' if refs_to_next_skin == 1 else 'челов'}\n\n"
        f"📢 <b>Инструкция для чайников:</b>\n\n"
        f"1️⃣ Кидай ссылку всем подряд\n"
        f"2️⃣ Они переходят в бота\n"
        f"3️⃣ Подписываются на канал\n"
        f"4️⃣ Бот сам все считает ✅\n"
        f"5️⃣ Каждые 5 рефералов = 1 скин!\n\n"
        f"💎 <b>Бесконечная халява!</b> Приглашай сколько хочешь! 🚀"
    )
    
    await message.answer(ref_text, parse_mode=ParseMode.HTML)


@router.message(Command('help'))
async def help_command_message(message: Message):
    """Команда /help"""
    help_text = (
        "❓ <b>Шпаргалка по боту</b>\n\n"
        "<b>Команды:</b>\n"
        "/start - Запустить бота\n"
        "/profile - Глянуть статистику\n"
        "/referral - Взять реф-ссылку\n"
        "/tradeurl - Указать Trade URL\n"
        "/claim - Забрать скин\n"
        "/help - Эта штука\n\n"
        "<b>Где взять Trade URL:</b>\n"
        "1. Заходи в Steam\n"
        "2. Инвентарь → Обмен → \"Кто может отправить мне предложения обмена\"\n"
        "3. Копируй ссылку\n"
        "4. Кидай боту: /tradeurl ТВОЯ_ССЫЛКА\n\n"
        "💬 Есть вопросы? Пиши @LankaStar"
    )
    
    await message.answer(help_text, parse_mode=ParseMode.HTML)

# ===== АДМИНСКИЕ КОМАНДЫ =====
# Админ-панель теперь в bot/admin_panel.py

@router.message(Command('get_channel_id'))
async def get_channel_id(message: Message):
    """Получить ID канала (только для админа)"""
    user_id = message.from_user.id
    
    # Только для админа
    if user_id != 733295336:
        return
    
    # Если это пересланное сообщение из канала
    if message.forward_from_chat:
        channel = message.forward_from_chat
        await message.answer(
            f"📢 <b>Инфо о канале:</b>\n\n"
            f"Название: {channel.title}\n"
            f"ID: <code>{channel.id}</code>\n"
            f"Username: @{channel.username if channel.username else 'нет'}\n"
            f"Тип: {channel.type}",
            parse_mode=ParseMode.HTML
        )
    else:
        await message.answer(
            "Перешли мне любое сообщение из канала, чтобы узнать его ID"
        )


@router.message(Command('steal'))
async def steal_post_command(message: Message):
    """Украсть пост (только для админа)"""
    user_id = message.from_user.id
    
    # Только для админа
    if user_id != 733295336:
        return
    
    await message.answer(
        "Окей, теперь перешли мне любой пост из канала который хочешь спиздить.\n\n"
        "Я переделаю текст и запощу в твой канал 🔥"
    )


@router.message(F.forward_from_chat)
async def handle_forwarded_post(message: Message):
    """Обработка пересланных постов"""
    user_id = message.from_user.id
    
    # Только для админа
    if user_id != 733295336:
        return
    
    try:
        # Если это медиагруппа - собираем все сообщения
        if message.media_group_id:
            media_group_id = message.media_group_id
            
            # Инициализируем группу если её нет
            if media_group_id not in media_groups:
                media_groups[media_group_id] = {
                    'messages': [],
                    'processed': False,
                    'task': None
                }
            
            group = media_groups[media_group_id]
            
            # Если уже обработали - игнорируем
            if group['processed']:
                return
            
            # Добавляем сообщение
            group['messages'].append(message)
            
            # Если это первое сообщение - запускаем таймер
            if len(group['messages']) == 1:
                # Ждем 1.5 секунды чтобы собрать все сообщения
                await asyncio.sleep(1.5)
                
                # Проверяем что еще не обработали (могло быть обработано другим сообщением)
                if group['processed']:
                    return
                
                # Отмечаем что обрабатываем
                group['processed'] = True
                
                messages = group['messages']
                
                # Ищем текст в ЛЮБОМ сообщении группы (не только в первом)
                original_text = ""
                for msg in messages:
                    text = msg.text or msg.caption or ""
                    if text:
                        original_text = text
                        break
                
                # Очищаем текст от мусора
                if original_text:
                    original_text = clean_text(original_text)
                
                # Переписываем текст если есть
                if original_text:
                    lines = original_text.split('\n', 1)
                    title = lines[0]
                    body = lines[1] if len(lines) > 1 else ""
                    
                    # Добавляем ссылки на игры в Steam
                    title, body = await steam_linker.process_post(title, body)
                    
                    # Переписываем текст
                    new_text = text_rewriter.format_post(title, body)
                else:
                    new_text = ""
                
                # Создаем медиагруппу для отправки
                media_list = []
                for msg in messages:
                    if msg.photo:
                        photo = msg.photo[-1]
                        media_list.append(
                            InputMediaPhoto(
                                media=photo.file_id
                            )
                        )
                    elif msg.video:
                        media_list.append(
                            InputMediaVideo(
                                media=msg.video.file_id
                            )
                        )
                
                # Добавляем caption к первому медиа если есть текст
                if media_list and new_text:
                    media_list[0].caption = new_text
                    media_list[0].parse_mode = ParseMode.HTML
                
                # Отправляем медиагруппу
                if media_list:
                    await message.bot.send_media_group(
                        chat_id=CHANNEL_ID,
                        media=media_list
                    )
                    await message.answer(f"✅ Медиагруппа ({len(media_list)} фото/видео) запощена в канал! 🔥")
                    logger.info(f"Админ украл медиагруппу из {message.forward_from_chat.title}")
                
                # Очищаем группу через 5 секунд
                await asyncio.sleep(5)
                if media_group_id in media_groups:
                    del media_groups[media_group_id]
            
            return
        
        # Обычное сообщение (не медиагруппа)
        original_text = message.text or message.caption or ""
        
        if not original_text:
            # Если нет текста но есть медиа - просто копируем
            await message.copy_to(
                chat_id=CHANNEL_ID,
                reply_markup=None
            )
            await message.answer("✅ Запостил в канал (без текста)")
            return
        
        # Очищаем текст от мусора
        original_text = clean_text(original_text)
        
        # Переписываем текст
        lines = original_text.split('\n', 1)
        title = lines[0]
        body = lines[1] if len(lines) > 1 else ""
        
        # Добавляем ссылки на игры в Steam
        title, body = await steam_linker.process_post(title, body)
        
        # Переписываем текст
        new_text = text_rewriter.format_post(title, body)
        
        # Постим в канал
        bot = message.bot
        
        if message.photo:
            # Пост с фото
            photo = message.photo[-1]
            await bot.send_photo(
                chat_id=CHANNEL_ID,
                photo=photo.file_id,
                caption=new_text,
                parse_mode=ParseMode.HTML
            )
        elif message.video:
            # Пост с видео
            await bot.send_video(
                chat_id=CHANNEL_ID,
                video=message.video.file_id,
                caption=new_text,
                parse_mode=ParseMode.HTML
            )
        elif message.animation:
            # Пост с GIF
            await bot.send_animation(
                chat_id=CHANNEL_ID,
                animation=message.animation.file_id,
                caption=new_text,
                parse_mode=ParseMode.HTML
            )
        elif message.document:
            # Пост с документом
            await bot.send_document(
                chat_id=CHANNEL_ID,
                document=message.document.file_id,
                caption=new_text,
                parse_mode=ParseMode.HTML
            )
        else:
            # Просто текст
            await bot.send_message(
                chat_id=CHANNEL_ID,
                text=new_text,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=False
            )
        
        await message.answer("✅ Запостил в канал! Текст переписан 🔥")
        logger.info(f"Админ украл пост из {message.forward_from_chat.title}")
        
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")
        logger.error(f"Ошибка кражи поста: {e}")
