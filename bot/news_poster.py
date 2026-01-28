import aiohttp
import feedparser
import logging
from datetime import datetime, timedelta
from typing import List, Dict
import asyncio
import random
import re

logger = logging.getLogger(__name__)

class NewsPoster:
    def __init__(self):
        # RSS ленты общих игровых новостей
        self.general_feeds = [
            'https://www.playground.ru/rss/news.xml',
            'https://stopgame.ru/rss/news.xml',
            'https://dtf.ru/rss/all',
            'https://www.igromania.ru/rss/all.rss',
        ]
        
        # RSS ленты про CS2 и киберспорт
        self.cs2_feeds = [
            'https://www.cybersport.ru/rss',  # Киберспорт
            'https://stopgame.ru/rss/news.xml',  # Новости CS
        ]
        
        self.last_posted = {}
    
    def is_cs2_related(self, title: str, summary: str) -> bool:
        """Проверить связана ли новость с CS2"""
        cs2_keywords = [
            'cs2', 'cs:2', 'counter-strike 2', 'counter strike 2',
            'контр-страйк', 'кс2', 'кс:2', 'counter-strike',
            'csgo', 'cs:go', 'valve', 'steam workshop',
            'major', 'blast', 'esl', 'faceit', 'hltv',
            's1mple', 'navi', 'faze', 'g2', 'vitality'
        ]
        
        text = (title + ' ' + summary).lower()
        return any(keyword in text for keyword in cs2_keywords)
    
    def clean_html(self, text: str) -> str:
        """Очистить текст от HTML тегов"""
        # Удаляем все HTML теги
        text = re.sub(r'<[^>]+>', '', text)
        # Удаляем лишние пробелы
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def is_interesting_news(self, title: str, summary: str) -> bool:
        """Проверить интересна ли новость"""
        keywords = [
            'бесплатн', 'халяв', 'раздач', 'free', 'скидк', 'промокод',
            'steam', 'epic', 'gog', 'cs2', 'cs:go', 'counter-strike',
            'dota', 'valorant', 'fortnite', 'apex', 'warzone',
            'слив', 'утечк', 'анонс', 'трейлер', 'геймплей',
            'обновлен', 'патч', 'dlc', 'дополнен'
        ]
        
        text = (title + ' ' + summary).lower()
        return any(keyword in text for keyword in keywords)
        
    async def fetch_rss_news(self, cs2_only: bool = False) -> List[Dict]:
        """Получить новости из RSS лент"""
        all_news = []
        
        # Выбираем источники в зависимости от типа
        feeds = self.cs2_feeds if cs2_only else self.general_feeds
        
        for feed_url in feeds:
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(feed_url, timeout=10) as response:
                        if response.status == 200:
                            content = await response.text()
                            feed = feedparser.parse(content)
                            
                            for entry in feed.entries[:10]:  # Берем последние 10 новостей
                                title = self.clean_html(entry.get('title', 'Без названия'))
                                summary = self.clean_html(entry.get('summary', ''))[:500]  # Увеличиваем до 500 символов
                                
                                # Пытаемся найти изображение
                                image_url = None
                                
                                # Ищем в media:content
                                if hasattr(entry, 'media_content') and entry.media_content:
                                    image_url = entry.media_content[0].get('url')
                                
                                # Ищем в enclosures
                                elif hasattr(entry, 'enclosures') and entry.enclosures:
                                    for enclosure in entry.enclosures:
                                        if enclosure.get('type', '').startswith('image'):
                                            image_url = enclosure.get('href')
                                            break
                                
                                # Ищем в media:thumbnail
                                elif hasattr(entry, 'media_thumbnail') and entry.media_thumbnail:
                                    image_url = entry.media_thumbnail[0].get('url')
                                
                                # Фильтруем новости
                                if cs2_only:
                                    # Для CS2 - только связанные с CS2
                                    if self.is_cs2_related(title, summary):
                                        news_item = {
                                            'title': title,
                                            'link': entry.get('link', ''),
                                            'summary': summary,
                                            'published': entry.get('published', ''),
                                            'source': feed.feed.get('title', 'Неизвестный источник'),
                                            'image': image_url,
                                            'is_cs2': True
                                        }
                                        all_news.append(news_item)
                                else:
                                    # Для общих - только интересные
                                    if self.is_interesting_news(title, summary):
                                        news_item = {
                                            'title': title,
                                            'link': entry.get('link', ''),
                                            'summary': summary,
                                            'published': entry.get('published', ''),
                                            'source': feed.feed.get('title', 'Неизвестный источник'),
                                            'image': image_url,
                                            'is_cs2': False
                                        }
                                        all_news.append(news_item)
            except Exception as e:
                logger.error(f"Ошибка получения RSS {feed_url}: {e}")
                continue
        
        return all_news
    
    def format_news_message(self, news: Dict) -> str:
        """Форматировать новость для поста"""
        # Добавляем эмодзи в зависимости от типа новости
        title_lower = news['title'].lower()
        
        # Специальные эмодзи для CS2
        if news.get('is_cs2'):
            if any(word in title_lower for word in ['major', 'турнир', 'чемпионат', 'финал']):
                emoji = '🏆'
            elif any(word in title_lower for word in ['обновлен', 'патч', 'update']):
                emoji = '🔄'
            elif any(word in title_lower for word in ['скин', 'skin', 'кейс', 'case']):
                emoji = '💎'
            else:
                emoji = '🎯'
        else:
            # Обычные эмодзи для других новостей
            if any(word in title_lower for word in ['бесплатн', 'халяв', 'раздач', 'free']):
                emoji = '🎁'
            elif any(word in title_lower for word in ['скидк', 'распродаж', 'sale']):
                emoji = '💰'
            elif any(word in title_lower for word in ['слив', 'утечк', 'leak']):
                emoji = '🔥'
            elif any(word in title_lower for word in ['анонс', 'трейлер', 'геймплей']):
                emoji = '🎮'
            else:
                emoji = '⚡️'
        
        message = f"{emoji} <b>{news['title']}</b>\n\n"
        
        # Разбиваем текст на тезисы
        if news.get('summary'):
            summary = news['summary']
            
            # Разбиваем на предложения
            sentences = re.split(r'[.!?]\s+', summary)
            
            # Берем первые 3-4 предложения как тезисы
            points = []
            for sentence in sentences[:4]:
                if len(sentence.strip()) > 20:  # Только содержательные предложения
                    points.append(f"• {sentence.strip()}")
            
            if points:
                message += '\n'.join(points) + '\n\n'
        
        message += f"🔗 <a href='{news['link']}'>Читать полностью</a>\n"
        message += f"📰 {news['source']}"
        
        return message
    
    async def get_random_news(self) -> Dict:
        """Получить случайную новость"""
        # 70% шанс новости про CS2
        import random
        is_cs2_news = random.random() < 0.7
        
        news_list = await self.fetch_rss_news(cs2_only=is_cs2_news)
        
        if not news_list:
            # Если нет новостей, пробуем другой тип
            news_list = await self.fetch_rss_news(cs2_only=not is_cs2_news)
        
        if not news_list:
            # Если совсем нет новостей, возвращаем дефолтное сообщение
            return {
                'title': 'CS2 - Получи бесплатный скин!',
                'summary': 'Приглашай друзей и получай скины CS2 совершенно бесплатно! Всего 5 друзей = 1 скин',
                'link': 'https://t.me/LankaSkins_bot',
                'source': 'LankaCS2',
                'is_cs2': True
            }
        
        # Фильтруем новости, которые уже постили недавно
        fresh_news = [
            news for news in news_list 
            if news['link'] not in self.last_posted or 
            (datetime.now() - self.last_posted[news['link']]).days > 1
        ]
        
        if not fresh_news:
            fresh_news = news_list
        
        selected_news = random.choice(fresh_news)
        self.last_posted[selected_news['link']] = datetime.now()
        
        return selected_news
    
    async def create_promo_post(self) -> str:
        """Создать промо-пост о боте"""
        promo_messages = [
            "🎁 <b>ХАЛЯВА! Бесплатные скины CS2!</b>\n\n"
            "Не трати деньги - получай скины бесплатно!\n\n"
            "✅ Всего 5 друзей = 1 скин (5-10₽)\n"
            "✅ Автоматическая выдача\n"
            "✅ Без вложений и обмана\n\n"
            "👉 Начни прямо сейчас: @LankaSkins_bot\n\n"
            "⚡️ Уже 100+ человек получили скины!",
            
            "🔥 <b>РАЗДАЧА СКИНОВ CS2!</b>\n\n"
            "Приглашай друзей и получай скины!\n\n"
            "💎 Как получить:\n"
            "• Запусти бота @LankaSkins_bot\n"
            "• Получи реферальную ссылку\n"
            "• Пригласи 5 друзей в канал\n"
            "• Получи скин автоматически!\n\n"
            "🚀 Без вложений, без обмана!",
            
            "💰 <b>ЛЕГКИЕ ДЕНЬГИ В CS2!</b>\n\n"
            "Получай скины за приглашение друзей!\n\n"
            "🎯 Условия:\n"
            "1️⃣ Подпишись на канал\n"
            "2️⃣ Пригласи 5 друзей\n"
            "3️⃣ Получи скин на 5-10₽\n\n"
            "🤖 Бот: @LankaSkins_bot\n"
            "⚡️ Все автоматически!",
            
            "⚡️ <b>БЕСПЛАТНЫЕ СКИНЫ CS2 ЗДЕСЬ!</b>\n\n"
            "Зарабатывай скины не выходя из дома!\n\n"
            "📱 Просто:\n"
            "• Получи ссылку в боте\n"
            "• Отправь друзьям\n"
            "• Получи скин!\n\n"
            "🎁 5 друзей = 1 скин\n"
            "🚀 Бот: @LankaSkins_bot\n\n"
            "💯 Проверено - работает!",
            
            "🎮 <b>ХАЛЯВНЫЕ СКИНЫ CS2!</b>\n\n"
            "Не покупай - получай бесплатно!\n\n"
            "✨ Что нужно:\n"
            "→ Пригласить 5 друзей\n"
            "→ Получить скин на 10₽\n"
            "→ Все автоматически!\n\n"
            "👉 @LankaSkins_bot\n\n"
            "🔥 Успей пока раздача работает!"
        ]
        
        return random.choice(promo_messages)
