import aiohttp
import logging
from typing import Optional, Dict, List
from config.settings import MARKET_API_KEY, MARKET_BASE_URL, MIN_SKIN_PRICE_RUB, MAX_SKIN_PRICE_RUB

logger = logging.getLogger(__name__)

class MarketAPI:
    def __init__(self):
        self.api_key = MARKET_API_KEY
        self.base_url = MARKET_BASE_URL
        self.min_price = MIN_SKIN_PRICE_RUB
        self.max_price = MAX_SKIN_PRICE_RUB
        
    async def get_cheap_skins(self, limit: int = 10) -> List[Dict]:
        """Получить список дешевых скинов"""
        try:
            url = f"{self.base_url}/v2/prices/class_instance/RUB.json"
            params = {'key': self.api_key}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        if not data.get('success'):
                            logger.error(f"API вернул ошибку: {data}")
                            return []
                        
                        # Фильтруем скины по цене
                        cheap_skins = []
                        items = data.get('items', {})
                        
                        for class_instance, item_data in items.items():
                            try:
                                price = float(item_data.get('price', 999999))
                                price_kopeks = int(price * 100)  # Конвертируем в копейки
                                
                                # Фильтруем по диапазону от 5 до 10 рублей
                                if self.min_price <= price_kopeks <= self.max_price:
                                    cheap_skins.append({
                                        'name': item_data.get('market_hash_name', 'Unknown'),
                                        'price': price,
                                        'price_kopeks': price_kopeks,
                                        'class_instance': class_instance
                                    })
                            except (ValueError, TypeError):
                                continue
                        
                        # Сортируем по цене и берем самые дешевые
                        cheap_skins.sort(key=lambda x: x['price'])
                        return cheap_skins[:limit]
                    else:
                        logger.error(f"Ошибка API: {response.status}")
                        return []
        except Exception as e:
            logger.error(f"Ошибка при получении скинов: {e}")
            return []
    
    def parse_trade_url(self, trade_url: str) -> Optional[Dict[str, str]]:
        """Парсинг Steam Trade URL"""
        try:
            # Пример: https://steamcommunity.com/tradeoffer/new/?partner=123456&token=AbCdEfGh
            if 'partner=' not in trade_url or 'token=' not in trade_url:
                return None
            
            partner = trade_url.split('partner=')[1].split('&')[0]
            token = trade_url.split('token=')[1].split('&')[0]
            
            return {'partner': partner, 'token': token}
        except Exception as e:
            logger.error(f"Ошибка парсинга trade URL: {e}")
            return None
    
    async def get_items_for_sale(self, hash_name: str) -> List[Dict]:
        """Получить список предметов на продажу по имени"""
        try:
            url = f"{self.base_url}/v2/search-item-by-hash-name-specific"
            params = {
                'key': self.api_key,
                'hash_name': hash_name
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data.get('success'):
                            return data.get('data', [])
                    return []
        except Exception as e:
            logger.error(f"Ошибка получения предметов: {e}")
            return []
    
    async def buy_skin(self, market_hash_name: str, partner: str, token: str, custom_id: str, price: float = None) -> Optional[Dict]:
        """Купить скин и отправить трейд"""
        try:
            # Сначала получаем список доступных предметов
            items = await self.get_items_for_sale(market_hash_name)
            
            if not items:
                logger.error(f"Предметы не найдены для: {market_hash_name}")
                return None
            
            # Берем первый доступный предмет
            item = items[0]
            item_id = item.get('id')
            
            if not item_id:
                logger.error("ID предмета не найден")
                return None
            
            # Используем метод BUY с POST запросом
            url = f"{self.base_url}/BUY/{item_id}/{partner}/{token}"
            params = {'key': self.api_key}
            
            logger.info(f"Попытка покупки скина: {market_hash_name} (ID: {item_id})")
            logger.info(f"URL: {url}")
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    response_text = await response.text()
                    logger.info(f"Ответ API (status {response.status}): {response_text}")
                    
                    if response.status == 200:
                        try:
                            data = await response.json()
                        except:
                            data = {'success': False, 'error': response_text}
                        
                        if data.get('success'):
                            logger.info(f"Скин куплен: {market_hash_name}")
                            return data
                        else:
                            error_msg = data.get('error', data.get('msg', str(data)))
                            logger.error(f"Ошибка покупки: {error_msg}")
                            return None
                    else:
                        logger.error(f"Ошибка API покупки: {response.status}, ответ: {response_text}")
                        return None
        except Exception as e:
            logger.error(f"Ошибка при покупке скина: {e}")
            return None
    
    async def check_operation_status(self, custom_id: str) -> Optional[Dict]:
        """Проверить статус операции"""
        try:
            url = f"{self.base_url}/operation-status"
            params = {
                'key': self.api_key,
                'custom_id': custom_id
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get('data', {}).get(custom_id)
                    return None
        except Exception as e:
            logger.error(f"Ошибка проверки статуса: {e}")
            return None
    
    async def get_balance(self) -> Optional[float]:
        """Получить баланс аккаунта"""
        try:
            url = f"{self.base_url}/v2/get-money"
            params = {'key': self.api_key}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data.get('success'):
                            money = float(data.get('money', 0))
                            logger.info(f"Баланс аккаунта: {money} RUB")
                            return money
                    logger.error(f"Ошибка получения баланса: {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Ошибка получения баланса: {e}")
            return None
    
    async def test_api(self) -> Dict:
        """Тестирование API"""
        result = {
            'balance': None,
            'cheap_skins': []
        }
        
        # Проверяем баланс
        result['balance'] = await self.get_balance()
        
        # Проверяем доступные скины
        result['cheap_skins'] = await self.get_cheap_skins(limit=3)
        
        return result
