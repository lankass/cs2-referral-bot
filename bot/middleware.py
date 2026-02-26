"""Middleware для проверки подписки на канал"""
import logging
from typing import Callable, Dict, Any, Awaitable, Union
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.enums import ParseMode
from config.settings import CHANNEL_ID, CHANNEL_USERNAME, ADMIN_USER_ID

logger = logging.getLogger(__name__)


class SubscriptionMiddleware(BaseMiddleware):
    """Middleware для проверки подписки на канал перед любым действием"""
    
    async def __call__(
        self,
        handler: Callable[[Union[Message, CallbackQuery], Dict[str, Any]], Awaitable[Any]],
        event: Union[Message, CallbackQuery],
        data: Dict[str, Any]
    ) -> Any:
        # Получаем user_id
        if isinstance(event, Message):
            user_id = event.from_user.id
            bot = event.bot
        elif isinstance(event, CallbackQuery):
            user_id = event.from_user.id
            bot = event.bot
        else:
            return await handler(event, data)
        
        # АДМИН ВСЕГДА ПРОХОДИТ БЕЗ ПРОВЕРКИ
        if user_id == ADMIN_USER_ID:
            return await handler(event, data)
        
        # Пропускаем команду /start и callback check_subscription
        if isinstance(event, Message) and event.text:
            if event.text.startswith('/start'):
                return await handler(event, data)
        
        if isinstance(event, CallbackQuery):
            if event.data == 'check_subscription':
                return await handler(event, data)
        
        # Проверяем подписку на канал
        try:
            member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
            is_subscribed = member.status in ['member', 'administrator', 'creator']
        except Exception as e:
            logger.error(f"Ошибка проверки подписки для {user_id}: {e}")
            is_subscribed = False
        
        if not is_subscribed:
            # Пользователь не подписан - показываем предупреждение
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📢 Подписаться на канал", url=f"https://t.me/{CHANNEL_USERNAME}")],
                [InlineKeyboardButton(text="✅ Проверить подписку", callback_data='check_subscription')]
            ])
            
            warning_text = (
                "❌ <b>Стоп!</b>\n\n"
                f"Чтобы пользоваться ботом, подпишись на канал @{CHANNEL_USERNAME}\n\n"
                "После подписки жми \"Проверить подписку\" 👇"
            )
            
            if isinstance(event, Message):
                await event.answer(
                    warning_text,
                    reply_markup=keyboard,
                    parse_mode=ParseMode.HTML
                )
            elif isinstance(event, CallbackQuery):
                await event.answer("❌ Сначала подпишись на канал!", show_alert=True)
                await event.message.edit_text(
                    warning_text,
                    reply_markup=keyboard,
                    parse_mode=ParseMode.HTML
                )
            
            return  # Блокируем дальнейшее выполнение
        
        # Подписан - продолжаем
        return await handler(event, data)
