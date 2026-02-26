import aiohttp
import feedparser
import logging
from datetime import datetime, timedelta
from typing import List, Dict
import asyncio
import random
import re
from bs4 import BeautifulSoup
from database.db import Database
from bot.text_rewriter import text_rewriter
from bot.steam_linker import steam_linker
from bot.cybersport_parser import cybersport_parser

logger = logging.getLogger(__name__)

class NewsPoster:
    def __init__(self):
        # ПРИОРИТЕТНЫЙ источник - бесплатные игры в Steam
        self.priority_feeds = [
            'https://freesteam.ru/feed/',
            'https://freegames.su/feed/',
        ]
        
        # RSS ленты ТОЛЬКО про CS2 и киберспорт (ТОЛЬКО РУССКИЕ!)
        self.cs2_feeds = [
            # Киберспорт
            'https://www.cybersport.ru/rss',
            'https://www.sports.ru/tribuna/blogs/csgo.xml',
            'https://www.championat.com/rss/cybersport.xml',
            
            # Игровые новости (активные)
            'https://stopgame.ru/rss/news.xml',
            'https://dtf.ru/rss/all',
            'https://www.playground.ru/rss/news.xml',
            'https://www.igromania.ru/rss/all.rss',
            'https://vgtimes.ru/rss/news.xml',
            'https://gamemag.ru/rss',
            'https://shazoo.ru/rss',
            
            # Дополнительные источники
            'https://www.ag.ru/rss/news',
            'https://kanobu.ru/rss/',
            'https://3dnews.ru/games/rss/',
            'https://www.overclockers.ru/rss/news/',
        ]
        
        # RSS ленты общих игровых новостей (ЗАПАСНОЙ вариант)
        self.general_feeds = [
            'https://www.igromania.ru/rss/all.rss',
            'https://www.ag.ru/rss/news',
            'https://kanobu.ru/rss/',
            'https://stopgame.ru/rss/news.xml',
            'https://dtf.ru/rss/all',
            'https://www.playground.ru/rss/news.xml',
            'https://vgtimes.ru/rss/news.xml',
            'https://gamemag.ru/rss',
            '3dnews.ru/games/rss/',
        ]
        
        self.db = Database()
    
    def is_cs2_related(self, title: str, summary: str) -> bool:
        """Проверить связана ли новость с CS2"""
        text = (title + ' ' + summary).lower()
        
        # Основные ключевые слова CS (РАСШИРЕННЫЙ список)
        cs2_keywords = [
            # Названия игры
            'cs2', 'cs:2', 'counter-strike 2', 'counter strike 2',
            'контр-страйк', 'кс2', 'кс:2', 'counter-strike',
            'csgo', 'cs:go', 'counter strike', 'контр страйк',
            'кс го', 'ксго', 'кс ', ' кс', 'counter strike',
            
            # Valve и Source
            'valve cs', 'valve counter', 'source 2 cs',
            
            # Турниры CS (РАСШИРЕНО)
            'major', 'blast', 'esl', 'faceit', 'iem', 'pgl', 
            'hltv', 'esl pro league', 'blast premier',
            'iem katowice', 'iem cologne', 'pgl major',
            'мажор', 'турнир cs', 'чемпионат cs',
            
            # Команды CS (РАСШИРЕНО)
            'navi', 'natus vincere', 'фазе', 'faze', 'g2 esports', 'g2',
            'vitality', 'team vitality', 'спирит', 'spirit', 
            'mouz', 'mousesports', 'heroic', 'team heroic',
            'astralis', 'астралис', 'liquid', 'team liquid',
            'fnatic', 'фнатик', 'virtus.pro', 'вп', 'вп кс',
            'cloud9', 'клауд9', 'ence', 'big', 'complexity',
            'furia', 'imperial', 'pain gaming', 'mibr',
            
            # Игроки CS (РАСШИРЕНО)
            's1mple', 'симпл', 'zywoo', 'зайву', 'donk', 'донк',
            'monesy', 'монеси', 'niko', 'нико', 'device', 'девайс',
            'electronic', 'электроник', 'perfecto', 'перфекто',
            'b1t', 'бит', 'flamez', 'флеймз', 'jl', 'джл',
            'sh1ro', 'шайро', 'chopper', 'чоппер', 'magixx', 'магикс',
            'frozen', 'фрозен', 'ropz', 'ропз', 'twistzz', 'твистз',
            'yekindar', 'екиндар', 'elige', 'элидж', 'rain', 'рейн',
            
            # Термины CS (РАСШИРЕНО)
            'скины cs', 'skins cs', 'кейсы cs', 'операция cs',
            'awp', 'ак-47', 'ak-47', 'desert eagle', 'дигл',
            'м4а4', 'm4a4', 'm4a1', 'м4а1', 'usp', 'юсп',
            'глок', 'glock', 'фамас', 'famas', 'галил', 'galil',
            'нож cs', 'knife cs', 'перчатки cs', 'gloves cs',
            'античит', 'vac ban', 'вак бан', 'overwatch cs',
            'рейтинг cs', 'ранг cs', 'премьер cs', 'premier cs',
            'мираж', 'mirage', 'инферно', 'inferno', 'дуст', 'dust',
            'нюк', 'nuke', 'овер', 'overpass', 'вертиго', 'vertigo',
            'анубис', 'anubis', 'древняя', 'ancient',
            
            # Обновления и патчи
            'патч cs', 'обновление cs', 'апдейт cs', 'update cs',
            'нерф cs', 'баф cs', 'nerf cs', 'buff cs',
            'баланс cs', 'изменения cs', 'фикс cs', 'fix cs',
            
            # Киберспорт общее (если упоминается с другими ключевыми словами)
            'киберспорт counter', 'esports counter', 'про игрок cs',
            'про команда cs', 'трансфер cs', 'состав cs', 'roster cs',
        ]
        
        return any(keyword in text for keyword in cs2_keywords)
    
    def clean_html(self, text: str) -> str:
        """Очистить текст от HTML тегов"""
        # Удаляем все HTML теги
        text = re.sub(r'<[^>]+>', '', text)
        # Удаляем лишние пробелы
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    async def fetch_full_article(self, url: str) -> str:
        """Получить полный текст статьи с сайта"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=15, headers=headers) as response:
                    if response.status == 200:
                        html = await response.text()
                        soup = BeautifulSoup(html, 'lxml')
                        
                        # Удаляем ненужные элементы
                        for tag in soup(['script', 'style', 'nav', 'header', 'footer', 'aside', 'iframe', 'form', 'button']):
                            tag.decompose()
                        
                        # Удаляем блоки с рекламой и комментариями
                        for class_name in ['ad', 'ads', 'advertisement', 'comments', 'related', 'sidebar', 'social', 'share']:
                            for tag in soup.find_all(class_=lambda x: x and class_name in x.lower()):
                                tag.decompose()
                        
                        # Ищем основной контент (разные сайты используют разные классы)
                        article = None
                        
                        # РАСШИРЕННЫЙ список селекторов для разных сайтов
                        selectors = [
                            # Общие
                            'article',
                            '[role="article"]',
                            '[itemprop="articleBody"]',
                            
                            # Классы контента
                            '.article-content',
                            '.article__content',
                            '.article-body',
                            '.article__body',
                            '.post-content',
                            '.post__content',
                            '.entry-content',
                            '.content',
                            '.main-content',
                            '.news-content',
                            '.news__content',
                            '.news-body',
                            '.news__body',
                            '.text-content',
                            '.full-text',
                            
                            # Специфичные для русских сайтов
                            '.b-article__text',
                            '.b-news__text',
                            '.material-text',
                            '.material__text',
                            '.publication__text',
                            '.story__text',
                            '.l-island-a',
                            '.js-mediator-article',
                            
                            # DTF, VC, TJ
                            '.content--full',
                            '.l-entry__content',
                            
                            # Playground
                            '.news-text',
                            '.article-text',
                            
                            # StopGame
                            '.article_text',
                            
                            # Igromania
                            '.article_content',
                            
                            # Запасные варианты
                            '.text',
                            '.body',
                            'main',
                            '#content',
                            '#article',
                        ]
                        
                        for selector in selectors:
                            article = soup.select_one(selector)
                            if article:
                                logger.info(f"Найден контент через селектор: {selector}")
                                break
                        
                        if article:
                            # Извлекаем текст из параграфов
                            paragraphs = article.find_all(['p', 'div'], recursive=True)
                            text_parts = []
                            
                            for p in paragraphs:
                                # Пропускаем пустые и слишком короткие блоки
                                text = p.get_text().strip()
                                
                                # Пропускаем блоки с рекламой и мусором
                                skip_words = [
                                    'реклама', 'advertisement', 'sponsored', 
                                    'источник изображения', 'источник изображений',
                                    'обзор ноутбука', 'обзор телевизора', 'обзор игрового',
                                    'итоги 20', 'подписывайтесь', 'следите за',
                                    'читайте также', 'смотрите также', 'по теме',
                                    'комментарии', 'поделиться', 'теги:',
                                    'автор:', 'редакция', 'материалы по теме'
                                ]
                                if any(word in text.lower() for word in skip_words):
                                    continue
                                
                                # Пропускаем слишком короткие и слишком длинные блоки
                                if 30 < len(text) < 500:  # От 30 до 500 символов
                                    text_parts.append(text)
                            
                            full_text = ' '.join(text_parts)
                            
                            # Очищаем от лишних пробелов
                            full_text = re.sub(r'\s+', ' ', full_text).strip()
                            
                            # Убираем повторяющиеся предложения (иногда парсер дублирует)
                            sentences = full_text.split('. ')
                            unique_sentences = []
                            seen = set()
                            for sent in sentences:
                                sent_clean = sent.strip().lower()
                                if sent_clean and sent_clean not in seen and len(sent_clean) > 20:
                                    unique_sentences.append(sent.strip())
                                    seen.add(sent_clean)
                            
                            full_text = '. '.join(unique_sentences)
                            if not full_text.endswith('.'):
                                full_text += '.'
                            
                            # Если текст слишком короткий - возможно парсинг не сработал
                            if len(full_text) < 100:
                                logger.warning(f"Текст слишком короткий ({len(full_text)} символов), возможно парсинг не сработал")
                                return ""
                            
                            # Ограничиваем длину (Telegram лимит на caption - 1024 символа)
                            # Берем максимум текста
                            if len(full_text) > 900:
                                full_text = full_text[:900]
                                last_period = full_text.rfind('.')
                                if last_period > 700:
                                    full_text = full_text[:last_period + 1]
                            
                            logger.info(f"Получен полный текст: {len(full_text)} символов")
                            return full_text
                        else:
                            logger.warning(f"Не найден контент статьи на {url}")
                        
                        return ""
        except asyncio.TimeoutError:
            logger.error(f"Таймаут при загрузке статьи {url}")
            return ""
        except Exception as e:
            logger.error(f"Ошибка парсинга статьи {url}: {e}")
            return ""
    
    def clean_text(self, text: str) -> str:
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
    
    def is_interesting_news(self, title: str, summary: str) -> bool:
        """Проверить интересна ли новость (ТОЛЬКО ИГРЫ!)"""
        text = (title + ' ' + summary).lower()
        
        # СНАЧАЛА исключаем НЕ игровые темы (РАСШИРЕННЫЙ список)
        exclude_keywords = [
            # Кино и сериалы
            'фильм', 'movie', 'кино', 'cinema', 'сериал', 'series', 'сезон сериала',
            'актер', 'actor', 'актриса', 'actress', 'режиссер', 'director',
            'netflix', 'hbo', 'disney+', 'кинотеатр', 'премьера фильма', 'премьер фильма',
            'оскар', 'oscar', 'каннский', 'cannes', 'венецианский', 'кинофестиваль',
            'трейлер фильма', 'постер фильма', 'афиша', 'кассовые сборы',
            'зверополис', 'зверопол', 'мультфильм', 'мультик', 'анимация disney',
            'пиксар', 'pixar', 'дримворкс', 'dreamworks',
            # Музыка
            'музыка', 'music', 'альбом', 'album', 'концерт', 'concert', 'песня', 'song',
            'певец', 'певица', 'музыкант', 'группа выступ', 'выступление артист',
            # Политика и новости
            'политика', 'politics', 'выборы', 'election', 'президент', 'правительство',
            'экономика', 'economy', 'бизнес', 'business', 'компания объявила',
            # Спорт (НЕ киберспорт)
            'футбол', 'хоккей', 'баскетбол', 'теннис', 'бокс', 'формула 1',
            'олимпиада', 'чемпионат мира по футболу', 'лига чемпионов uefa',
            # Технологии (если не про игры)
            'iphone', 'samsung', 'android обновление', 'ios обновление',
            # Книги
            'книга', 'book', 'роман', 'автор книги', 'издательство',
        ]
        
        # Проверяем что нет исключенных тем
        if any(keyword in text for keyword in exclude_keywords):
            return False
        
        # Игровые ключевые слова (ОБЯЗАТЕЛЬНО должны быть!)
        game_keywords = [
            # Платформы (СИЛЬНЫЙ сигнал)
            'steam', 'epic games', 'gog', 'playstation', 'xbox', 'nintendo',
            # Популярные игры
            'cs2', 'cs:go', 'counter-strike', 'dota', 'valorant', 'fortnite',
            'apex', 'warzone', 'pubg', 'gta', 'minecraft', 'roblox',
            'league of legends', 'overwatch', 'destiny', 'warcraft',
            'elden ring', 'cyberpunk', 'witcher', 'skyrim', 'fallout',
            'resident evil', 'silent hill', 'final fantasy', 'zelda',
            # Игровые термины (КОНКРЕТНЫЕ)
            'геймплей', 'gameplay', 'dlc', 'дополнение для игры',
            'патч игры', 'обновление игры', 'релиз игры', 'выход игры',
            'анонс игры', 'скины в игре', 'кейсы', 'лутбокс',
            'battle pass', 'боевой пропуск', 'игровой сезон',
            'турнир по', 'киберспорт', 'esports', 'major', 'про игрок',
            'геймер', 'игрок в', 'стример играет',
            # Халява в играх (КОНКРЕТНО про игры)
            'бесплатн в steam', 'раздача игр', 'халява steam',
            'скидка на игр', 'распродажа игр', 'промокод на игр',
            # Разработчики игр
            'valve', 'riot games', 'blizzard', 'ubisoft', 'ea games', 'activision',
            'rockstar games', 'bethesda', 'cd projekt', 'fromsoftware',
            # Игровые консоли
            'ps5', 'ps4', 'xbox series', 'nintendo switch',
        ]
        
        # Проверяем что есть игровые ключевые слова
        has_game_keywords = any(keyword in text for keyword in game_keywords)
        
        # Дополнительная проверка: если есть слово "игра" - это хороший знак
        has_game_word = any(word in text for word in ['игра', 'игры', 'игре', 'игру', 'game', 'games'])
        
        # Возвращаем True только если есть игровые ключевые слова ИЛИ явно упоминается "игра"
        return has_game_keywords or has_game_word
        
    async def fetch_rss_news(self, cs2_only: bool = False, priority_only: bool = False) -> List[Dict]:
        """Получить новости из RSS лент"""
        all_news = []
        
        # Выбираем источники в зависимости от типа
        if priority_only:
            feeds = self.priority_feeds
        elif cs2_only:
            feeds = self.cs2_feeds
        else:
            feeds = self.general_feeds
        
        for feed_url in feeds:
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(feed_url, timeout=10) as response:
                        if response.status == 200:
                            content = await response.text()
                            feed = feedparser.parse(content)
                            
                            # Берем только первые 50 новостей (самые свежие)
                            for entry in feed.entries[:50]:
                                title = self.clean_html(entry.get('title', 'Без названия'))
                                
                                # БЕРЕМ ПОЛНЫЙ КОНТЕНТ, а не обрезанный summary!
                                full_text = ""
                                
                                # Пробуем разные поля для получения ПОЛНОГО текста
                                if hasattr(entry, 'content') and entry.content:
                                    # content обычно содержит полный текст
                                    full_text = self.clean_html(entry.content[0].get('value', ''))
                                elif hasattr(entry, 'description'):
                                    # description может быть полнее чем summary
                                    full_text = self.clean_html(entry.get('description', ''))
                                elif hasattr(entry, 'summary'):
                                    # summary как запасной вариант
                                    full_text = self.clean_html(entry.get('summary', ''))
                                
                                # Если текст все равно пустой - берем хоть что-то
                                if not full_text:
                                    full_text = self.clean_html(entry.get('summary', ''))
                                
                                # НЕ ОБРЕЗАЕМ! Берем весь текст как есть
                                summary = full_text
                                
                                # Пытаемся найти изображение
                                image_url = None
                                
                                # Ищем в media:content
                                if hasattr(entry, 'media_content') and entry.media_content:
                                    for media in entry.media_content:
                                        url = media.get('url', '')
                                        if url and any(ext in url.lower() for ext in ['.jpg', '.jpeg', '.png', '.webp']):
                                            image_url = url
                                            break
                                
                                # Ищем в enclosures
                                if not image_url and hasattr(entry, 'enclosures') and entry.enclosures:
                                    for enclosure in entry.enclosures:
                                        if enclosure.get('type', '').startswith('image'):
                                            image_url = enclosure.get('href')
                                            break
                                
                                # Ищем в media:thumbnail
                                if not image_url and hasattr(entry, 'media_thumbnail') and entry.media_thumbnail:
                                    for thumb in entry.media_thumbnail:
                                        url = thumb.get('url', '')
                                        if url:
                                            image_url = url
                                            break
                                
                                # Ищем картинку в содержимом (content)
                                if not image_url and hasattr(entry, 'content') and entry.content:
                                    for content in entry.content:
                                        value = content.get('value', '')
                                        # Ищем img теги
                                        img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', value)
                                        if img_match:
                                            image_url = img_match.group(1)
                                            break
                                
                                # Ищем в summary
                                if not image_url and hasattr(entry, 'summary'):
                                    img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', entry.summary)
                                    if img_match:
                                        image_url = img_match.group(1)
                                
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
    
    def make_text_casual(self, text: str) -> str:
        """Сделать текст более живым и разговорным"""
        # Замены для более живого языка
        replacements = {
            'Разработчики': 'Разрабы',
            'разработчики': 'разрабы',
            'Пользователи': 'Юзеры',
            'пользователи': 'юзеры',
            'обновление': 'апдейт',
            'Обновление': 'Апдейт',
            'выпустили': 'запилили',
            'Выпустили': 'Запилили',
            'представили': 'показали',
            'Представили': 'Показали',
            'анонсировали': 'анонсили',
            'Анонсировали': 'Анонсили',
            'сообщили': 'рассказали',
            'Сообщили': 'Рассказали',
            'опубликовали': 'выложили',
            'Опубликовали': 'Выложили',
            'доступен': 'можно хватать',
            'Доступен': 'Можно хватать',
            'бесплатно': 'нахаляву',
            'Бесплатно': 'Нахаляву',
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text
    
    async def format_news_message(self, news: Dict) -> str:
        """Форматировать новость для поста"""
        # Очищаем текст от мусора
        title = self.clean_text(news['title'])
        
        # Если есть готовый text (из cybersport парсера) - используем его
        if 'text' in news:
            summary = self.clean_text(news['text'])
        else:
            # Иначе берем summary из RSS
            summary = self.clean_text(news.get('summary', ''))
            
            # Пытаемся получить полный текст статьи
            if news.get('link'):
                logger.info(f"Пытаюсь получить полный текст статьи: {news['link']}")
                full_text = await self.fetch_full_article(news['link'])
                
                if full_text:
                    # Если получили полный текст - используем его
                    if len(full_text) > len(summary):
                        logger.info(f"✅ Получен полный текст статьи ({len(full_text)} символов) вместо summary ({len(summary)} символов)")
                        summary = full_text
                    else:
                        logger.info(f"⚠️ Полный текст короче summary, оставляю summary")
                else:
                    logger.warning(f"❌ Не удалось получить полный текст, используем summary ({len(summary)} символов)")
        
        # Проверяем язык - если английский, переводим на русский
        # Простая проверка: если больше 30% латиницы - это английский
        latin_chars = sum(1 for c in summary if c.isalpha() and ord(c) < 128)
        total_chars = sum(1 for c in summary if c.isalpha())
        
        if total_chars > 0 and latin_chars / total_chars > 0.3:
            logger.info("🌐 Обнаружен английский текст, перевожу на русский...")
            # Простой перевод ключевых слов
            translations = {
                'defeated': 'победила',
                'beat': 'обыграла',
                'won': 'выиграла',
                'lost': 'проиграла',
                'advanced': 'прошла',
                'eliminated': 'выбыла',
                'qualified': 'квалифицировалась',
                'tournament': 'турнир',
                'match': 'матч',
                'game': 'игра',
                'team': 'команда',
                'player': 'игрок',
                'final': 'финал',
                'semifinal': 'полуфинал',
                'quarterfinal': 'четвертьфинал',
                'round': 'раунд',
                'map': 'карта',
                'score': 'счет',
                'victory': 'победа',
                'defeat': 'поражение',
            }
            
            for eng, rus in translations.items():
                summary = re.sub(r'\b' + eng + r'\b', rus, summary, flags=re.IGNORECASE)
                title = re.sub(r'\b' + eng + r'\b', rus, title, flags=re.IGNORECASE)
        
        # Добавляем ссылки на игры в Steam
        title, summary = await steam_linker.process_post(title, summary)
        
        # Переписываем в свой стиль
        formatted_text = text_rewriter.format_post(title, summary, add_intro=True, add_ending=True)
        
        return formatted_text
    
    async def get_random_news(self) -> Dict:
        """Получить случайную новость (БЕЗ отметки о публикации!)"""
        import random
        
        # НОВОЕ РАСПРЕДЕЛЕНИЕ:
        # 30% шанс - приоритетные новости (freesteam.ru - бесплатные игры)
        # 50% шанс - новости про CS2 из RSS
        # 20% шанс - общие игровые новости
        rand = random.random()
        
        if rand < 0.3:
            # Приоритет - бесплатные игры
            logger.info("🎁 Ищу бесплатные игры...")
            news_list = await self.fetch_rss_news(priority_only=True)
            if not news_list:
                # Если нет - пробуем CS2
                logger.info("❌ Нет халявы, ищу CS2...")
                news_list = await self.fetch_rss_news(cs2_only=True)
        elif rand < 0.8:
            # CS2 новости из RSS (30% шанс!)
            logger.info("🎯 Ищу CS2 новости из RSS...")
            news_list = await self.fetch_rss_news(cs2_only=True)
            if not news_list:
                # Если нет CS2 - берем общие
                logger.info("❌ Нет CS2, беру общие игровые...")
                news_list = await self.fetch_rss_news(cs2_only=False)
        else:
            # Общие игровые новости (10%)
            logger.info("🎮 Ищу общие игровые новости...")
            news_list = await self.fetch_rss_news(cs2_only=False)
        
        if not news_list:
            # Если нет новостей, пробуем любой тип
            logger.warning("⚠️ Нет новостей, пробую любой тип...")
            news_list = await self.fetch_rss_news(cs2_only=False)
        
        if not news_list:
            # Если совсем нет новостей, пробуем ВСЕ источники подряд
            logger.warning("⚠️ Все еще нет новостей, пробую ВСЕ источники...")
            all_feeds = self.priority_feeds + self.cs2_feeds + self.general_feeds
            
            for feed_url in all_feeds:
                try:
                    async with aiohttp.ClientSession() as session:
                        async with session.get(feed_url, timeout=10) as response:
                            if response.status == 200:
                                content = await response.text()
                                feed = feedparser.parse(content)
                                
                                for entry in feed.entries[:20]:
                                    title = self.clean_html(entry.get('title', ''))
                                    summary = self.clean_html(entry.get('summary', ''))
                                    
                                    # Берем ЛЮБУЮ игровую новость
                                    if title and summary:
                                        news_list.append({
                                            'title': title,
                                            'link': entry.get('link', ''),
                                            'summary': summary,
                                            'published': entry.get('published', ''),
                                            'source': feed.feed.get('title', 'Неизвестный источник'),
                                            'image': None,
                                            'is_cs2': False
                                        })
                                
                                if news_list:
                                    logger.info(f"✅ Нашел новости в {feed_url}")
                                    break
                except Exception as e:
                    logger.error(f"Ошибка при попытке получить из {feed_url}: {e}")
                    continue
        
        if not news_list:
            # Если ВООБЩЕ нет новостей - возвращаем None
            logger.error("❌ Совсем нет новостей из всех источников!")
            return None
        
        # Просто возвращаем случайную новость (проверку на повтор делаем при постинге)
        selected_news = random.choice(news_list)
        logger.info(f"✅ Выбрана новость: {selected_news['title'][:50]}... (CS2: {selected_news.get('is_cs2', False)})")
        
        return selected_news
    
    async def create_promo_post(self) -> str:
        """Создать промо-пост о боте"""
        promo_messages = [
            "🎁 <b>ХАЛЯВА ДЕТЕКТЕД!</b>\n\n"
            "Бесплатные скины CS2 без смс и регистрации (почти) 😏\n\n"
            "Как фармить:\n"
            "• Зови 5 друзей в канал\n"
            "• Получай скин\n"
            "• Профит! 💰\n\n"
            "👉 @LankaSkins_bot\n\n"
            "P.S. Работает, проверено мамой 🤝",
            
            "🔥 <b>МАМКИНЫ СКИНЕРЫ, СЮДА!</b>\n\n"
            "Устал просить у мамы на скины? Есть решение!\n\n"
            "Схема простая:\n"
            "1️⃣ Заходишь в бота @LankaSkins_bot\n"
            "2️⃣ Зовешь 5 друзей (или врагов, неважно)\n"
            "3️⃣ Получаешь скин\n"
            "4️⃣ Флексишь перед пацанами 😎\n\n"
            "Без обмана, все честно! 💯",
            
            "💎 <b>СКИНЫ ЗА ВОЗДУХ?!</b>\n\n"
            "Да, это реально работает 🤯\n\n"
            "Что нужно:\n"
            "→ 5 друзей (можно из дискорда)\n"
            "→ 2 минуты времени\n"
            "→ Скин у тебя в кармане! 🎯\n\n"
            "Бот: @LankaSkins_bot\n\n"
            "Пока ты думаешь - другие уже получают 🏃‍♂️",
            
            "⚡️ <b>ЛЕГКИЕ СКИНЫ (НЕ КЛИКБЕЙТ)</b>\n\n"
            "Реальная схема без развода:\n\n"
            "✨ Приглашаешь 5 друзей\n"
            "✨ Бот дает скин\n"
            "✨ Все автоматом, без геморроя\n\n"
            "👉 @LankaSkins_bot\n\n"
            "Уже 200+ человек получили, ты чего ждешь? 🤔",
            
            "🎮 <b>ВНИМАНИЕ! РАЗДАЧА СКИНОВ!</b>\n\n"
            "Не, ну серьезно, это работает 😅\n\n"
            "Условия:\n"
            "• Пригласи 5 друзей в канал\n"
            "• Получи скин CS2 (5-10₽)\n"
            "• Радуйся жизни 🎉\n\n"
            "Бот: @LankaSkins_bot\n\n"
            "Без подвоха, проверено лично! 🔥",
            
            "💰 <b>СКИНЫ НАХАЛЯВУ!</b>\n\n"
            "Короче, есть тема...\n\n"
            "Зовешь 5 друзей → получаешь скин\n"
            "Все просто, как дважды два 🧮\n\n"
            "Бот делает все сам:\n"
            "✓ Считает рефералов\n"
            "✓ Выдает скин\n"
            "✓ Ты просто кайфуешь 😎\n\n"
            "👉 @LankaSkins_bot\n\n"
            "Го фармить вместе! 🚀"
        ]
        
        return random.choice(promo_messages)
