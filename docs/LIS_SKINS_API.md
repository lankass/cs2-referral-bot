# LIS-SKINS API Integration

Интеграция с маркетплейсом [lis-skins.com](https://lis-skins.com) для покупки скинов CS2/CS:GO, Dota 2 и Rust.

## Документация API

Официальная документация: https://lis-skins.stoplight.io/docs/lis-skins

## Получение API ключа

1. Зайдите на [lis-skins.com](https://lis-skins.com)
2. Авторизуйтесь через Steam
3. Перейдите в профиль → API
4. Создайте новый API ключ

## Настройка

Добавьте в `.env`:

```env
LIS_SKINS_API_KEY=ваш_api_ключ
LIS_SKINS_BASE_URL=https://api.lis-skins.com/v1
```

## Использование

### Базовый пример

```python
from bot.lis_skins_api import LisSkinsAPI

api = LisSkinsAPI("ваш_api_ключ")

# Получить баланс
balance = await api.get_balance()
print(f"Баланс: ${balance}")

# Найти дешевые скины
skins = await api.get_cheap_skins(
    game='csgo',
    limit=10,
    min_price=0.05,
    max_price=1.0
)

for skin in skins:
    print(f"{skin['name']}: ${skin['price']}")

await api.close()
```

## Основные методы

### get_balance()
Получить баланс аккаунта в USD.

```python
balance = await api.get_balance()
# Возвращает: float или None
```

### search_skins()
Поиск скинов с фильтрами.

```python
result = await api.search_skins(
    game='csgo',           # csgo, dota2, rust
    price_from=0.05,       # Минимальная цена
    price_to=10.0,         # Максимальная цена
    sort_by='lowest_price', # oldest, newest, lowest_price, highest_price
    only_unlocked=1,       # 0 или 1
    cursor=None            # Для пагинации
)

# Возвращает:
# {
#   'data': [список скинов],
#   'meta': {'per_page': 200, 'next_cursor': '...'}
# }
```

### get_cheap_skins()
Быстрый способ получить дешевые скины.

```python
skins = await api.get_cheap_skins(
    game='csgo',
    limit=10,
    min_price=0.05,
    max_price=1.0
)
# Возвращает: List[Dict]
```

### buy_skins()
Купить скины для пользователя.

```python
purchase = await api.buy_skins(
    skin_ids=[125345, 125346],  # ID скинов (макс 100)
    partner='123456789',         # partner из Trade URL
    token='AbCdEfGh',           # token из Trade URL
    max_price=5.0,              # Опционально: макс цена
    custom_id='user_123',       # Опционально: уникальный ID
    skip_unavailable=True       # Игнорировать недоступные
)

# Возвращает:
# {
#   'purchase_id': 55,
#   'steam_id': '76561198050648523',
#   'created_at': '2024-07-22T14:50:08.000000Z',
#   'skins': [...]
# }
```

### get_purchase_info()
Получить информацию о покупке.

```python
info = await api.get_purchase_info(purchase_id=55)
```

### get_purchase_history()
Получить историю покупок.

```python
history = await api.get_purchase_history(cursor=None)
# Возвращает: {'data': [...], 'meta': {...}}
```

## Структура данных скина

```python
{
    'id': 125350,                                    # ID для покупки
    'name': 'StatTrak™ MP9 | Featherweight (FT)',  # Название
    'price': 0.12,                                  # Цена в USD
    'unlock_at': None,                              # Дата разблокировки или None
    'item_class_id': '6025479089',                  # Class ID для картинки
    'created_at': '2024-07-22T11:31:01.000000Z',   # Дата добавления
    'item_float': '0.281342178583145',             # Float (только CS2)
    'name_tag': None,                               # Name Tag (только CS2)
    'stickers': [...]                               # Стикеры (только CS2)
}
```

## Получение картинки скина

Используйте `item_class_id` для получения изображения:

```
https://community.cloudflare.steamstatic.com/economy/image/class/730/{item_class_id}/200fx200f
```

Пример:
```
https://community.cloudflare.steamstatic.com/economy/image/class/730/6025479089/200fx200f
```

## Парсинг Steam Trade URL

```python
# Trade URL формат:
# https://steamcommunity.com/tradeoffer/new/?partner=123456789&token=AbCdEfGh

def parse_trade_url(url: str) -> dict:
    partner = url.split('partner=')[1].split('&')[0]
    token = url.split('token=')[1].split('&')[0]
    return {'partner': partner, 'token': token}
```

## Лимиты API

- Rate Limiting: см. [документацию](https://lis-skins.stoplight.io/docs/lis-skins/jv12mbf8b11v7-rate-limiting)
- Максимум 100 скинов за одну покупку
- Пагинация: 200 скинов на страницу

## WebSockets

Для получения новых скинов в реальном времени используйте WebSockets:
https://lis-skins.stoplight.io/docs/lis-skins/18tfgbuyo9zwn-web-sockets

## Telegram канал

Новости API: [@lis_skins_api](https://t.me/lis_skins_api)

## Тестирование

```bash
python3 bot/lis_skins_api.py
```

Вывод:
```
=== Тест подключения ===
Подключено: True
Баланс: 0.83 USD
Скины доступны: True

=== Дешевые скины ===
Найдено скинов: 5
  - MAC-10 | Monkeyflage (Well-Worn): $0.08 (ID: 332886539)
  ...
```
