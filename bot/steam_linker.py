"""
Автоматический поиск игр в Steam и добавление ссылок
"""
import re
import aiohttp
import logging
from typing import Optional, Dict, List

logger = logging.getLogger(__name__)


class SteamLinker:
    """Находит игры в тексте и добавляет ссылки на Steam"""
    
    # Популярные игры и их Steam ID (для быстрого доступа)
    POPULAR_GAMES = {
        'counter-strike 2': 'https://store.steampowered.com/app/730/CounterStrike_2/',
        'cs2': 'https://store.steampowered.com/app/730/CounterStrike_2/',
        'cs:go': 'https://store.steampowered.com/app/730/CounterStrike_2/',
        'csgo': 'https://store.steampowered.com/app/730/CounterStrike_2/',
        'dota 2': 'https://store.steampowered.com/app/570/Dota_2/',
        'dota': 'https://store.steampowered.com/app/570/Dota_2/',
        'team fortress 2': 'https://store.steampowered.com/app/440/Team_Fortress_2/',
        'tf2': 'https://store.steampowered.com/app/440/Team_Fortress_2/',
        'pubg': 'https://store.steampowered.com/app/578080/PUBG_BATTLEGROUNDS/',
        'apex legends': 'https://store.steampowered.com/app/1172470/Apex_Legends/',
        'rust': 'https://store.steampowered.com/app/252490/Rust/',
        'gta 5': 'https://store.steampowered.com/app/271590/Grand_Theft_Auto_V/',
        'gta v': 'https://store.steampowered.com/app/271590/Grand_Theft_Auto_V/',
        'grand theft auto v': 'https://store.steampowered.com/app/271590/Grand_Theft_Auto_V/',
        'elden ring': 'https://store.steampowered.com/app/1245620/ELDEN_RING/',
        'cyberpunk 2077': 'https://store.steampowered.com/app/1091500/Cyberpunk_2077/',
        'red dead redemption 2': 'https://store.steampowered.com/app/1174180/Red_Dead_Redemption_2/',
        'rdr2': 'https://store.steampowered.com/app/1174180/Red_Dead_Redemption_2/',
        'the witcher 3': 'https://store.steampowered.com/app/292030/The_Witcher_3_Wild_Hunt/',
        'witcher 3': 'https://store.steampowered.com/app/292030/The_Witcher_3_Wild_Hunt/',
        'valorant': 'https://playvalorant.com/',  # Не в Steam
        'fortnite': 'https://www.fortnite.com/',  # Не в Steam
        'league of legends': 'https://www.leagueoflegends.com/',  # Не в Steam
        'lol': 'https://www.leagueoflegends.com/',  # Не в Steam
        'minecraft': 'https://www.minecraft.net/',  # Не в Steam
        'overwatch 2': 'https://overwatch.blizzard.com/',  # Не в Steam
        'call of duty': 'https://www.callofduty.com/',  # Не в Steam
        'warzone': 'https://www.callofduty.com/warzone',  # Не в Steam
        'destiny 2': 'https://store.steampowered.com/app/1085660/Destiny_2/',
        'rainbow six siege': 'https://store.steampowered.com/app/359550/Tom_Clancys_Rainbow_Six_Siege/',
        'r6': 'https://store.steampowered.com/app/359550/Tom_Clancys_Rainbow_Six_Siege/',
        'left 4 dead 2': 'https://store.steampowered.com/app/550/Left_4_Dead_2/',
        'l4d2': 'https://store.steampowered.com/app/550/Left_4_Dead_2/',
        'half-life': 'https://store.steampowered.com/app/70/HalfLife/',
        'portal 2': 'https://store.steampowered.com/app/620/Portal_2/',
        'terraria': 'https://store.steampowered.com/app/105600/Terraria/',
        'stardew valley': 'https://store.steampowered.com/app/413150/Stardew_Valley/',
        'among us': 'https://store.steampowered.com/app/945360/Among_Us/',
        'fall guys': 'https://store.steampowered.com/app/1097150/Fall_Guys/',
        'rocket league': 'https://store.steampowered.com/app/252950/Rocket_League/',
        'payday 2': 'https://store.steampowered.com/app/218620/PAYDAY_2/',
        'dying light 2': 'https://store.steampowered.com/app/534380/Dying_Light_2_Stay_Human/',
        'resident evil 4': 'https://store.steampowered.com/app/2050650/Resident_Evil_4/',
        're4': 'https://store.steampowered.com/app/2050650/Resident_Evil_4/',
        'baldurs gate 3': 'https://store.steampowered.com/app/1086940/Baldurs_Gate_3/',
        'bg3': 'https://store.steampowered.com/app/1086940/Baldurs_Gate_3/',
        'starfield': 'https://store.steampowered.com/app/1716740/Starfield/',
        'hogwarts legacy': 'https://store.steampowered.com/app/990080/Hogwarts_Legacy/',
        'sons of the forest': 'https://store.steampowered.com/app/1326470/Sons_Of_The_Forest/',
        'palworld': 'https://store.steampowered.com/app/1623730/Palworld/',
        'lethal company': 'https://store.steampowered.com/app/1966720/Lethal_Company/',
        'helldivers 2': 'https://store.steampowered.com/app/553850/HELLDIVERS_2/',
    }
    
    # Кэш найденных игр
    _cache: Dict[str, Optional[str]] = {}
    
    async def search_steam(self, game_name: str) -> Optional[str]:
        """Поиск игры в Steam через API"""
        try:
            # Проверяем кэш
            cache_key = game_name.lower().strip()
            if cache_key in self._cache:
                return self._cache[cache_key]
            
            # Поиск через Steam API
            async with aiohttp.ClientSession() as session:
                # Steam Search API (неофициальный, но работает)
                url = f"https://store.steampowered.com/api/storesearch/?term={game_name}&l=russian&cc=RU"
                
                async with session.get(url, timeout=5) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        if data.get('items') and len(data['items']) > 0:
                            # Берем первый результат
                            app_id = data['items'][0]['id']
                            steam_url = f"https://store.steampowered.com/app/{app_id}/"
                            
                            # Сохраняем в кэш
                            self._cache[cache_key] = steam_url
                            logger.info(f"Найдена игра в Steam: {game_name} -> {steam_url}")
                            
                            return steam_url
            
            # Не найдено
            self._cache[cache_key] = None
            return None
            
        except Exception as e:
            logger.error(f"Ошибка поиска в Steam: {e}")
            return None
    
    def find_game_names(self, text: str) -> List[str]:
        """Находит названия игр в тексте"""
        found_games = []
        text_lower = text.lower()
        
        # Ищем популярные игры
        for game_name in self.POPULAR_GAMES.keys():
            # Ищем целое слово или фразу
            pattern = r'\b' + re.escape(game_name) + r'\b'
            if re.search(pattern, text_lower, re.IGNORECASE):
                found_games.append(game_name)
        
        # Ищем паттерны типа "игра X", "в X", "для X"
        # Например: "обновление для Dota 2", "в CS2", "игра Rust"
        patterns = [
            r'(?:игра|игре|игры|в|для|про)\s+([A-ZА-Я][a-zа-я0-9\s:]+(?:\d+)?)',
            r'([A-ZА-Я][a-zа-я]+(?:\s+\d+)?)\s+(?:получила|получил|вышла|вышел|анонс)',
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                game_name = match.group(1).strip()
                if len(game_name) > 3 and game_name.lower() not in found_games:
                    found_games.append(game_name)
        
        return found_games
    
    async def add_links_to_text(self, text: str) -> str:
        """Добавляет ссылки на игры в текст"""
        if not text:
            return text
        
        # Находим игры в тексте
        game_names = self.find_game_names(text)
        
        if not game_names:
            return text
        
        # Для каждой игры ищем ссылку
        links_to_add = {}
        
        for game_name in game_names:
            game_lower = game_name.lower().strip()
            
            # Проверяем популярные игры
            if game_lower in self.POPULAR_GAMES:
                links_to_add[game_name] = self.POPULAR_GAMES[game_lower]
            else:
                # Ищем через Steam API
                steam_url = await self.search_steam(game_name)
                if steam_url:
                    links_to_add[game_name] = steam_url
        
        # Добавляем ссылки в текст
        modified_text = text
        
        for game_name, url in links_to_add.items():
            # Ищем все вхождения игры (с учетом регистра)
            pattern = r'\b' + re.escape(game_name) + r'\b'
            
            # Заменяем на ссылку в HTML формате
            replacement = f'<a href="{url}">{game_name}</a>'
            modified_text = re.sub(pattern, replacement, modified_text, flags=re.IGNORECASE)
        
        return modified_text
    
    async def process_post(self, title: str, body: str) -> tuple[str, str]:
        """Обрабатывает пост целиком (заголовок + текст)"""
        # Добавляем ссылки в заголовок
        new_title = await self.add_links_to_text(title)
        
        # Добавляем ссылки в текст
        new_body = await self.add_links_to_text(body)
        
        return new_title, new_body


# Глобальный экземпляр
steam_linker = SteamLinker()
