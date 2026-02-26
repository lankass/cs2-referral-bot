import aiohttp
import logging
from typing import Optional, Dict, List

logger = logging.getLogger(__name__)

class LisSkinsAPI:
    """
    API клиент для lis-skins.com
    Документация: https://lis-skins.stoplight.io/docs/lis-skins
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.lis-skins.com/v1"
        self.session = None
        
    async def _get_session(self) -> aiohttp.ClientSession:
        """Получить или создать сессию с правильными заголовками"""
        if self.session is None or self.session.closed:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/json',
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json',
            }
            self.session = aiohttp.ClientSession(headers=headers)
        return self.session
    
    async def close(self):
        """Закрыть сессию"""
        if self.session and not self.session.closed:
            await self.session.close()
    
    async def _request(self, method: str, endpoint: str, params: Dict = None, data: Dict = None) -> Optional[Dict]:
        """Базовый метод для запросов к API"""
        try:
            session = await self._get_session()
            url = f"{self.base_url}{endpoint}"
            
            logger.info(f"{method} {url}")
            
            async with session.request(method, url, params=params, json=data, timeout=30) as response:
                text = await response.text()
                logger.info(f"Response status: {response.status}")
                
                # API возвращает 200 для GET и 201 для POST (Created)
                if response.status in [200, 201]:
                    try:
                        result = await response.json()
                        logger.info(f"API Success: {response.status}")
                        return result
                    except:
                        logger.error(f"Не удалось распарсить JSON: {text[:200]}")
                        return None
                else:
                    logger.error(f"Ошибка API: {response.status}, {text[:200]}")
                    return None
                    
        except Exception as e:
            logger.error(f"Ошибка запроса к API: {e}")
            return None
    
    async def get_balance(self) -> Optional[float]:
        """Получить баланс аккаунта"""
        data = await self._request('GET', '/user/balance')
        if data and 'data' in data and 'balance' in data['data']:
            return float(data['data']['balance'])
        return None
    
    async def search_skins(self, game: str = 'csgo', price_from: float = None, price_to: float = None,
                          sort_by: str = 'lowest_price', only_unlocked: int = 1, 
                          cursor: str = None) -> Dict:
        """
        Поиск скинов
        
        Args:
            game: Игра (csgo, dota2, rust)
            price_from: Минимальная цена
            price_to: Максимальная цена
            sort_by: Сортировка (oldest, newest, lowest_price, highest_price)
            only_unlocked: Только разблокированные скины (0 или 1)
            cursor: Курсор для пагинации
            
        Returns:
            Dict с ключами 'data' (список скинов) и 'meta' (пагинация)
        """
        params = {
            'game': game,
            'sort_by': sort_by,
            'only_unlocked': only_unlocked,
        }
        
        if price_from is not None:
            params['price_from'] = price_from
        if price_to is not None:
            params['price_to'] = price_to
        if cursor:
            params['cursor'] = cursor
            
        data = await self._request('GET', '/market/search', params=params)
        return data or {'data': [], 'meta': {}}
    
    async def get_cheap_skins(self, game: str = 'csgo', limit: int = 10, 
                             min_price: float = 0.05, max_price: float = 10.0) -> List[Dict]:
        """Получить список дешевых скинов"""
        result = await self.search_skins(
            game=game, 
            price_from=min_price, 
            price_to=max_price,
            sort_by='lowest_price',
            only_unlocked=1
        )
        
        items = result.get('data', [])
        return items[:limit]
    
    async def buy_skins(self, skin_ids: List[int], partner: str, token: str, 
                       max_price: float = None, custom_id: str = None,
                       skip_unavailable: bool = True) -> Optional[Dict]:
        """
        Купить скины
        
        Args:
            skin_ids: Список ID скинов (макс 100)
            partner: partner из Steam Trade URL
            token: token из Steam Trade URL
            max_price: Максимальная цена для ограничения покупки
            custom_id: Уникальный ID для предотвращения двойных покупок
            skip_unavailable: Игнорировать недоступные скины
            
        Returns:
            Dict с информацией о покупке
        """
        data = {
            'ids': skin_ids,
            'partner': partner,
            'token': token,
            'skip_unavailable': skip_unavailable,
        }
        
        if max_price is not None:
            data['max_price'] = max_price
        if custom_id:
            data['custom_id'] = custom_id
        
        result = await self._request('POST', '/market/buy', data=data)
        return result.get('data') if result else None
    
    async def get_purchase_info(self, purchase_id: int) -> Optional[Dict]:
        """Получить информацию о покупке"""
        params = {'purchase_id': purchase_id}
        result = await self._request('GET', '/market/purchase', params=params)
        return result.get('data') if result else None
    
    async def get_purchase_history(self, cursor: str = None) -> Dict:
        """Получить историю покупок"""
        params = {}
        if cursor:
            params['cursor'] = cursor
        
        data = await self._request('GET', '/market/history', params=params)
        return data or {'data': [], 'meta': {}}
    
    async def test_connection(self) -> Dict:
        """Тестирование подключения к API"""
        result = {
            'connected': False,
            'balance': None,
            'skins_available': False,
            'error': None
        }
        
        try:
            # Проверяем баланс
            balance = await self.get_balance()
            if balance is not None:
                result['connected'] = True
                result['balance'] = balance
            
            # Проверяем доступность скинов
            skins_data = await self.search_skins(game='csgo', price_to=1.0)
            if skins_data.get('data'):
                result['skins_available'] = True
                
        except Exception as e:
            result['error'] = str(e)
            logger.error(f"Ошибка тестирования API: {e}")
        
        return result


# Пример использования
async def main():
    api = LisSkinsAPI("f3accb50-be41-423f-852a-5681604bc49a")
    
    try:
        # Тестируем подключение
        print("=== Тест подключения ===")
        test_result = await api.test_connection()
        print(f"Подключено: {test_result['connected']}")
        print(f"Баланс: {test_result['balance']} USD")
        print(f"Скины доступны: {test_result['skins_available']}")
        
        if test_result['error']:
            print(f"Ошибка: {test_result['error']}")
            return
        
        # Получаем дешевые скины
        print("\n=== Дешевые скины ===")
        cheap_skins = await api.get_cheap_skins(limit=5, min_price=0.05, max_price=1.0)
        print(f"Найдено скинов: {len(cheap_skins)}")
        for skin in cheap_skins:
            print(f"  - {skin.get('name')}: ${skin.get('price')} (ID: {skin.get('id')})")
            print(f"    Разблокирован: {skin.get('unlock_at') or 'Да'}")
            
    finally:
        await api.close()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
