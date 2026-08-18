import aiosqlite

DB_NAME = "tracker.db"

async def init_db():
    """Инициализация базы данных и создание таблицы."""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                platform TEXT,
                article TEXT,
                name TEXT,
                last_price INTEGER
            )
        ''')
        await db.commit()

async def add_item(user_id: int, platform: str, article: str, name: str, price: int) -> bool:
    """Добавляет товар в базу. Возвращает False, если товар уже отслеживается этим пользователем."""
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute('SELECT id FROM items WHERE user_id = ? AND platform = ? AND article = ?', (user_id, platform, article)) as cursor:
            if await cursor.fetchone():
                return False
        
        await db.execute('INSERT INTO items (user_id, platform, article, name, last_price) VALUES (?, ?, ?, ?, ?)', 
                         (user_id, platform, article, name, price))
        await db.commit()
        return True

async def get_user_items(user_id: int):
    """Возвращает все товары, которые отслеживает конкретный пользователь."""
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute('SELECT platform, article, name, last_price FROM items WHERE user_id = ?', (user_id,)) as cursor:
            return await cursor.fetchall()

async def get_all_items():
    """Возвращает все товары в базе для фоновой проверки цен."""
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute('SELECT id, user_id, platform, article, name, last_price FROM items') as cursor:
            return await cursor.fetchall()

async def update_price(item_id: int, new_price: int):
    """Обновление цены товара."""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('''
            UPDATE items SET last_price = ? WHERE id = ?
        ''', (new_price, item_id))
        await db.commit()

async def clear_user_items(user_id: int):
    """Удаляет все отслеживаемые товары пользователя."""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('DELETE FROM items WHERE user_id = ?', (user_id,))
        await db.commit()

async def delete_item(user_id: int, platform: str, article: str):
    """Удаляет товар из отслеживания."""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('DELETE FROM items WHERE user_id = ? AND platform = ? AND article = ?', (user_id, platform, article))
        await db.commit()
