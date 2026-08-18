import aiohttp
import re
import logging

async def parse_item(url: str):
    """
    Парсинг цены игры через официальное открытое API Steam.
    Работает на 100% стабильно и не блокируется.
    """
    # Ищем app_id (ID игры) в ссылке
    # Пример: https://store.steampowered.com/app/1086940/Baldurs_Gate_3/
    match = re.search(r'/app/(\d+)', url)
    if match:
        app_id = match.group(1)
    elif url.isdigit():
        app_id = url
    else:
        return None
        
    api_url = f"https://store.steampowered.com/api/appdetails?appids={app_id}&cc=ru"
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(api_url, timeout=10) as response:
                if response.status != 200:
                    return None
                    
                data = await response.json()
                
                # Steam API возвращает словарь с ключом = app_id
                if str(app_id) not in data or not data[str(app_id)].get('success'):
                    return None
                    
                game_data = data[str(app_id)]['data']
                name = game_data.get('name', 'Неизвестная игра')
                
                # Проверяем, бесплатная ли игра
                if game_data.get('is_free'):
                    price = 0
                    initial_price = 0
                    discount_percent = 0
                else:
                    # Получаем информацию о цене (price_overview)
                    price_info = game_data.get('price_overview', {})
                    # 'final' - это текущая цена со скидкой (в копейках), поэтому делим на 100
                    price = price_info.get('final', 0) // 100
                    initial_price = price_info.get('initial', 0) // 100
                    discount_percent = price_info.get('discount_percent', 0)
                    
                return {
                    "platform": "steam",
                    "article": app_id,
                    "name": name,
                    "price": price,
                    "initial_price": initial_price,
                    "discount_percent": discount_percent
                }
        except Exception as e:
            logging.error(f"Ошибка парсинга Steam: {e}")
            return None
