"""
Парсер новостей с cybersport.ru/tags/cs2
"""
import aiohttp
import logging
from bs4 import BeautifulSoup
from typing import List, Dict
import re

logger = logging.getLogger(__name__)


class CybersportParser:
    """Парсер новостей CS2 с cybersport.ru"""
    
    def __init__(self):
        self.base_url = "https://www.cybersport.ru"
        self.cs2_tag_url = f"{self.base_url}/tags/cs2"
    
    async def get_cs2_news_list(self, limit: int = 20) -> List[Dict]:
        """Получить список новостей CS2"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(self.cs2_tag_url, headers=headers, timeout=15) as response:
                    if response.status != 200:
                        logger.error(f"Ошибка загрузки страницы: {response.status}")
                        return []
                    
                    html = await response.text()
                    soup = BeautifulSoup(html, 'lxml')
                    
                    news_list = []
                    
                    # Ищем все ссылки на новости CS2
                    all_links = soup.find_all('a', href=True)
                    
                    seen_urls = set()
                    
                    for link in all_links:
                        href = link.get('href', '')
                        
                        # Фильтруем только новости CS2
                        if not href or '/tags/cs2/' not in href:
                            continue
                        
                        # Преобразуем URL: /tags/cs2/название -> /cs2/news/название
                        if '/tags/cs2/' in href:
                            href = href.replace('/tags/cs2/', '/cs2/news/')
                        
                        # Полный URL
                        if not href.startswith('http'):
                            url = self.base_url + href
                        else:
                            url = href
                        
                        if url in seen_urls:
                            continue
                        
                        seen_urls.add(url)
                        
                        # Заголовок - текст ссылки
                        title = link.get_text().strip()
                        
                        # Убираем время в начале (12:32, 10:11 и т.д.)
                        title = re.sub(r'^\d{1,2}:\d{2}', '', title).strip()
                        
                        if not title or len(title) < 10:
                            continue
                        
                        news_list.append({
                            'title': title,
                            'url': url
                        })
                        
                        if len(news_list) >= limit:
                            break
                    
                    logger.info(f"Найдено {len(news_list)} новостей CS2 на cybersport.ru")
                    return news_list
                    
        except Exception as e:
            logger.error(f"Ошибка парсинга списка новостей: {e}")
            return []
    
    async def parse_news_article(self, url: str) -> Dict:
        """Спарсить полную новость по URL"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, timeout=15) as response:
                    if response.status != 200:
                        logger.error(f"Ошибка загрузки статьи {url}: {response.status}")
                        return None
                    
                    html = await response.text()
                    soup = BeautifulSoup(html, 'lxml')
                    
                    # Удаляем мусор
                    for tag in soup(['script', 'style', 'nav', 'header', 'footer', 'aside', 'iframe']):
                        tag.decompose()
                    
                    # Заголовок
                    title = None
                    title_selectors = ['h1', '.article-title', '.news-title', '.title']
                    for selector in title_selectors:
                        title_elem = soup.select_one(selector)
                        if title_elem:
                            title = title_elem.get_text().strip()
                            break
                    
                    # Картинка - ищем главное изображение статьи
                    image_url = None
                    
                    # Пробуем разные варианты
                    img_selectors = [
                        'article img',
                        '.article-image img',
                        '.news-image img',
                        '.content img',
                        'img[src*="cybersport"]',
                    ]
                    
                    for selector in img_selectors:
                        img = soup.select_one(selector)
                        if img:
                            image_url = img.get('src') or img.get('data-src')
                            if image_url:
                                # Полный URL
                                if not image_url.startswith('http'):
                                    image_url = self.base_url + image_url
                                break
                    
                    # Текст статьи
                    text = ""
                    text_selectors = [
                        'article',
                        '.article-content',
                        '.news-content',
                        '.content',
                        '.text',
                    ]
                    
                    for selector in text_selectors:
                        article = soup.select_one(selector)
                        if article:
                            # Извлекаем параграфы
                            paragraphs = article.find_all(['p', 'div'], recursive=True)
                            text_parts = []
                            
                            for p in paragraphs:
                                p_text = p.get_text().strip()
                                # Пропускаем короткие и мусорные блоки
                                if 30 < len(p_text) < 500:
                                    text_parts.append(p_text)
                            
                            text = ' '.join(text_parts)
                            break
                    
                    # Очищаем текст
                    text = re.sub(r'\s+', ' ', text).strip()
                    
                    # Ограничиваем длину
                    if len(text) > 850:
                        text = text[:850]
                        last_period = text.rfind('.')
                        if last_period > 600:
                            text = text[:last_period + 1]
                        else:
                            text = text + '...'
                    
                    if not title or not text:
                        logger.warning(f"Не удалось спарсить статью {url}")
                        return None
                    
                    logger.info(f"✅ Спарсил: {title[:50]}... | Картинка: {'✅' if image_url else '❌'}")
                    
                    return {
                        'title': title,
                        'text': text,
                        'image': image_url,
                        'url': url,
                        'source': 'Cybersport.ru',
                        'is_cs2': True
                    }
                    
        except Exception as e:
            logger.error(f"Ошибка парсинга статьи {url}: {e}")
            return None
    
    async def get_random_cs2_news(self) -> Dict:
        """Получить случайную свежую новость CS2"""
        import random
        
        # Получаем список новостей
        news_list = await self.get_cs2_news_list(limit=20)
        
        if not news_list:
            return None
        
        # Пробуем спарсить случайные новости (до 5 попыток)
        for _ in range(5):
            news_item = random.choice(news_list)
            article = await self.parse_news_article(news_item['url'])
            
            if article and article.get('image'):  # Только с картинкой
                return article
        
        return None


# Глобальный экземпляр
cybersport_parser = CybersportParser()
