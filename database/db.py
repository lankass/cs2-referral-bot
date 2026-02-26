"""
Database класс с использованием SQLAlchemy
"""
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict
from sqlalchemy import create_engine, select, func, delete
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import IntegrityError
from config.settings import DATABASE_PATH
from database.models_sqlalchemy import Base, User, Referral, SkinTransaction, PostedNews, BotSettings

logger = logging.getLogger(__name__)


class Database:
    def __init__(self):
        self.engine = create_engine(f'sqlite:///{DATABASE_PATH}', echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
    
    async def init_db(self):
        """Инициализация базы данных"""
        Base.metadata.create_all(self.engine)
        logger.info("База данных инициализирована (SQLAlchemy)")
    
    def _get_session(self) -> Session:
        """Получить сессию"""
        return self.SessionLocal()
    
    async def add_user(self, user_id: int, username: Optional[str], first_name: str, referrer_id: Optional[int] = None) -> bool:
        """Добавить нового пользователя"""
        session = self._get_session()
        try:
            user = User(
                user_id=user_id,
                username=username,
                first_name=first_name,
                referrer_id=referrer_id
            )
            session.add(user)
            session.commit()
            return True
        except IntegrityError:
            session.rollback()
            return False
        finally:
            session.close()
    
    async def get_user(self, user_id: int) -> Optional[Dict]:
        """Получить пользователя"""
        session = self._get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                return {
                    'user_id': user.user_id,
                    'username': user.username,
                    'first_name': user.first_name,
                    'trade_url': user.trade_url,
                    'referrer_id': user.referrer_id,
                    'referral_count': user.referral_count,
                    'skin_received': user.skin_received,
                    'skins_claimed': user.skins_claimed,
                    'created_at': user.created_at
                }
            return None
        finally:
            session.close()
    
    async def update_trade_url(self, user_id: int, trade_url: str):
        """Обновить трейд ссылку пользователя"""
        session = self._get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                user.trade_url = trade_url
                session.commit()
        finally:
            session.close()
    
    async def add_referral(self, referrer_id: int, referred_id: int) -> bool:
        """Добавить реферала"""
        session = self._get_session()
        try:
            referral = Referral(
                referrer_id=referrer_id,
                referred_id=referred_id
            )
            session.add(referral)
            
            # Увеличить счетчик рефералов
            user = session.query(User).filter(User.user_id == referrer_id).first()
            if user:
                user.referral_count += 1
            
            session.commit()
            return True
        except IntegrityError:
            session.rollback()
            return False
        finally:
            session.close()
    
    async def get_referral_count(self, user_id: int) -> int:
        """Получить количество рефералов"""
        session = self._get_session()
        try:
            count = session.query(func.count(Referral.id)).filter(
                Referral.referrer_id == user_id,
                Referral.is_valid == 1
            ).scalar()
            return count or 0
        finally:
            session.close()
    
    async def mark_skin_received(self, user_id: int):
        """Отметить что пользователь получил скин"""
        session = self._get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                user.skin_received = 1
                user.skins_claimed += 1
                session.commit()
        finally:
            session.close()
    
    async def get_available_skins_count(self, user_id: int) -> int:
        """Получить количество доступных скинов для получения"""
        session = self._get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                # Каждые 5 рефералов = 1 скин
                available = (user.referral_count // 5) - user.skins_claimed
                return max(0, available)
            return 0
        finally:
            session.close()
    
    async def add_skin_transaction(self, user_id: int, item_name: str, price_rub: int, trade_id: Optional[str] = None):
        """Добавить транзакцию скина"""
        session = self._get_session()
        try:
            transaction = SkinTransaction(
                user_id=user_id,
                item_name=item_name,
                price_rub=price_rub,
                trade_id=trade_id
            )
            session.add(transaction)
            session.commit()
        finally:
            session.close()
    
    async def get_stats(self) -> Dict:
        """Получить статистику бота"""
        session = self._get_session()
        try:
            total_users = session.query(func.count(User.user_id)).scalar() or 0
            skins_given = session.query(func.count(User.user_id)).filter(User.skin_received == 1).scalar() or 0
            total_referrals = session.query(func.count(Referral.id)).filter(Referral.is_valid == 1).scalar() or 0
            
            return {
                'total_users': total_users,
                'skins_given': skins_given,
                'total_referrals': total_referrals
            }
        finally:
            session.close()
    
    async def is_news_posted(self, news_link: str, news_title: str = None) -> bool:
        """Проверить была ли новость уже опубликована (по ссылке или заголовку)"""
        session = self._get_session()
        try:
            # Нормализуем ссылку (убираем параметры типа utm_source, fbclid и т.д.)
            normalized_link = self._normalize_url(news_link)
            
            # Проверяем по нормализованной ссылке
            all_news = session.query(PostedNews).all()
            
            for posted in all_news:
                # Сравниваем нормализованные ссылки
                posted_normalized = self._normalize_url(posted.news_link)
                if normalized_link == posted_normalized:
                    logger.info(f"Дубль по ссылке: {news_link}")
                    return True
            
            # Если передан заголовок - проверяем и по нему
            if news_title:
                # Нормализуем заголовок (убираем лишние пробелы, приводим к нижнему регистру)
                normalized_title = ' '.join(news_title.lower().split())
                
                # Убираем стоп-слова для более точного сравнения
                stop_words = {'в', 'на', 'и', 'с', 'по', 'для', 'из', 'к', 'о', 'от', 'до', 'за', 'the', 'a', 'an', 'in', 'on', 'at', 'to', 'for', 'of', 'with'}
                title_words = [w for w in normalized_title.split() if w not in stop_words and len(w) > 2]
                
                for posted in all_news:
                    posted_title = ' '.join(posted.news_title.lower().split())
                    posted_words = [w for w in posted_title.split() if w not in stop_words and len(w) > 2]
                    
                    # Если заголовки совпадают на 70% или больше - считаем дублем
                    similarity = self._similarity_words(title_words, posted_words)
                    if similarity > 0.7:
                        logger.info(f"Дубль по заголовку ({similarity:.0%}): '{news_title}' похож на '{posted.news_title}'")
                        return True
            
            return False
        finally:
            session.close()
    
    def _normalize_url(self, url: str) -> str:
        """Нормализовать URL (убрать параметры отслеживания)"""
        import re
        from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
        
        try:
            parsed = urlparse(url)
            
            # Убираем параметры отслеживания
            if parsed.query:
                params = parse_qs(parsed.query)
                # Список параметров которые нужно убрать
                tracking_params = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 
                                 'fbclid', 'gclid', 'yclid', 'ref', 'source', '_ga', 'mc_cid', 'mc_eid']
                
                # Оставляем только значимые параметры
                clean_params = {k: v for k, v in params.items() if k not in tracking_params}
                clean_query = urlencode(clean_params, doseq=True) if clean_params else ''
                
                parsed = parsed._replace(query=clean_query)
            
            # Убираем fragment (#)
            parsed = parsed._replace(fragment='')
            
            # Убираем trailing slash
            path = parsed.path.rstrip('/')
            parsed = parsed._replace(path=path)
            
            return urlunparse(parsed).lower()
        except:
            # Если не удалось распарсить - возвращаем как есть
            return url.lower()
    
    def _similarity_words(self, words1: list, words2: list) -> float:
        """Вычислить схожесть двух списков слов (0.0 - 1.0)"""
        if not words1 or not words2:
            return 0.0
        
        set1 = set(words1)
        set2 = set(words2)
        
        intersection = set1.intersection(set2)
        union = set1.union(set2)
        
        return len(intersection) / len(union) if union else 0.0
    
    async def mark_news_posted(self, news_link: str, news_title: str):
        """Отметить новость как опубликованную"""
        session = self._get_session()
        try:
            news = PostedNews(
                news_link=news_link,
                news_title=news_title
            )
            session.add(news)
            session.commit()
        except IntegrityError:
            session.rollback()
        finally:
            session.close()
    
    async def cleanup_old_news(self, days: int = 30):
        """Удалить старые записи о новостях (старше N дней)"""
        session = self._get_session()
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            deleted = session.query(PostedNews).filter(PostedNews.posted_at < cutoff_date).delete()
            session.commit()
            return deleted
        finally:
            session.close()
    
    async def clear_old_news(self, days: int = 30):
        """Алиас для cleanup_old_news"""
        return await self.cleanup_old_news(days)
    
    # ===== МЕТОДЫ ДЛЯ НАСТРОЕК БОТА =====
    
    async def get_setting(self, key: str) -> Optional[str]:
        """Получить значение настройки"""
        session = self._get_session()
        try:
            setting = session.query(BotSettings).filter(BotSettings.key == key).first()
            return setting.value if setting else None
        finally:
            session.close()
    
    async def set_setting(self, key: str, value: str):
        """Установить значение настройки"""
        session = self._get_session()
        try:
            setting = session.query(BotSettings).filter(BotSettings.key == key).first()
            if setting:
                setting.value = value
                setting.updated_at = datetime.utcnow()
            else:
                setting = BotSettings(key=key, value=value)
                session.add(setting)
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Ошибка при сохранении настройки {key}: {e}")
        finally:
            session.close()
    
    async def get_last_promo_time(self) -> Optional[datetime]:
        """Получить время последнего промо-поста"""
        value = await self.get_setting('last_promo_time')
        if value:
            try:
                return datetime.fromisoformat(value)
            except:
                return None
        return None
    
    async def set_last_promo_time(self, dt: datetime):
        """Сохранить время последнего промо-поста"""
        await self.set_setting('last_promo_time', dt.isoformat())

    # ===== МЕТОДЫ ДЛЯ АДМИН-ПАНЕЛИ =====
    
    async def get_total_users(self) -> int:
        """Получить общее количество пользователей"""
        session = self.Session()
        try:
            return session.query(User).count()
        finally:
            session.close()
    
    async def get_total_referrals(self) -> int:
        """Получить общее количество рефералов"""
        session = self.Session()
        try:
            return session.query(Referral).count()
        finally:
            session.close()
    
    async def get_total_skins_given(self) -> int:
        """Получить общее количество выданных скинов"""
        session = self.Session()
        try:
            return session.query(SkinTransaction).count()
        finally:
            session.close()
    
    async def get_users_registered_today(self) -> int:
        """Получить количество пользователей зарегистрированных сегодня"""
        session = self.Session()
        try:
            today = datetime.utcnow().date()
            return session.query(User).filter(
                func.date(User.created_at) == today
            ).count()
        finally:
            session.close()
    
    async def get_referrals_today(self) -> int:
        """Получить количество рефералов за сегодня"""
        session = self.Session()
        try:
            today = datetime.utcnow().date()
            return session.query(Referral).filter(
                func.date(Referral.created_at) == today
            ).count()
        finally:
            session.close()
    
    async def get_skins_given_today(self) -> int:
        """Получить количество выданных скинов за сегодня"""
        session = self.Session()
        try:
            today = datetime.utcnow().date()
            return session.query(SkinTransaction).filter(
                func.date(SkinTransaction.created_at) == today
            ).count()
        finally:
            session.close()
    
    async def get_users_registered_week(self) -> int:
        """Получить количество пользователей за неделю"""
        session = self.Session()
        try:
            week_ago = datetime.utcnow() - timedelta(days=7)
            return session.query(User).filter(
                User.created_at >= week_ago
            ).count()
        finally:
            session.close()
    
    async def get_referrals_week(self) -> int:
        """Получить количество рефералов за неделю"""
        session = self.Session()
        try:
            week_ago = datetime.utcnow() - timedelta(days=7)
            return session.query(Referral).filter(
                Referral.created_at >= week_ago
            ).count()
        finally:
            session.close()
    
    async def get_skins_given_week(self) -> int:
        """Получить количество выданных скинов за неделю"""
        session = self.Session()
        try:
            week_ago = datetime.utcnow() - timedelta(days=7)
            return session.query(SkinTransaction).filter(
                SkinTransaction.created_at >= week_ago
            ).count()
        finally:
            session.close()
    
    async def get_recent_users(self, limit: int = 20) -> list:
        """Получить последних пользователей"""
        session = self.Session()
        try:
            users = session.query(User).order_by(
                User.created_at.desc()
            ).limit(limit).all()
            
            return [{
                'user_id': u.user_id,
                'username': u.username,
                'first_name': u.first_name,
                'skins_claimed': u.skins_claimed,
                'created_at': u.created_at
            } for u in users]
        finally:
            session.close()
    
    async def get_top_referrers(self, limit: int = 10) -> list:
        """Получить топ рефереров"""
        session = self.Session()
        try:
            results = session.query(
                Referral.referrer_id,
                func.count(Referral.id).label('count')
            ).group_by(
                Referral.referrer_id
            ).order_by(
                func.count(Referral.id).desc()
            ).limit(limit).all()
            
            return [{
                'referrer_id': r.referrer_id,
                'count': r.count
            } for r in results]
        finally:
            session.close()
    
    async def get_recent_transactions(self, limit: int = 15) -> list:
        """Получить последние транзакции"""
        session = self.Session()
        try:
            transactions = session.query(SkinTransaction).order_by(
                SkinTransaction.created_at.desc()
            ).limit(limit).all()
            
            return [{
                'user_id': t.user_id,
                'skin_name': t.skin_name,
                'price_rub': t.price_rub,
                'created_at': t.created_at
            } for t in transactions]
        finally:
            session.close()
