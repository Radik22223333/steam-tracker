import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from dotenv import load_dotenv
from apscheduler.schedulers.asyncio import AsyncIOScheduler

import database
import parser

load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "ВАШ_ТОКЕН")

logging.basicConfig(level=logging.INFO)

bot = Bot(token=TELEGRAM_BOT_TOKEN)
dp = Dispatcher()

# --- ФОНОВЫЕ ЗАДАЧИ ---

async def check_prices():
    """Фоновая задача: проверяет цены на игры в Steam."""
    logging.info("Начинаю проверку цен в Steam...")
    items = await database.get_all_items()
    
    for item_id, user_id, platform, app_id, name, last_price in items:
        data = await parser.parse_item(str(app_id))
        if not data:
            continue
            
        new_price = data['price']
        
        # Если цена изменилась в меньшую сторону (скидка!)
        if new_price < last_price:
            link = f"https://store.steampowered.com/app/{app_id}/"
            
            if data.get('discount_percent', 0) > 0:
                price_text = f"<s>{data['initial_price']} руб.</s> <b>{new_price} руб.</b> (-{data['discount_percent']}%)"
            else:
                price_text = f"<b>{new_price} руб.</b>"
                
            msg = (
                f"🔥 <b>СКИДКА В STEAM!</b>\n\n"
                f"🎮 <b>Игра:</b> {name}\n"
                f"💰 <b>Новая цена:</b> {price_text}\n"
                f"📉 <i>(До скидки вы отслеживали её по {last_price} руб.)</i>\n\n"
                f"🔗 <a href='{link}'>Перейти в магазин</a>"
            )
            try:
                await bot.send_message(user_id, msg, parse_mode="HTML")
            except Exception as e:
                logging.error(f"Ошибка отправки пользователю {user_id}: {e}")
            
            # Обновляем цену в базе
            await database.update_price(item_id, new_price)
            
        # Если цена выросла (распродажа закончилась)
        elif new_price > last_price:
            await database.update_price(item_id, new_price)

        await asyncio.sleep(1)
        
    logging.info("Проверка цен завершена.")

# --- ОБРАБОТЧИКИ БОТА ---

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "👋 Привет! Я — трекер скидок <b>Steam</b> 🎮.\n\n"
        "Отправь мне <b>ссылку</b> на любую игру, и я запомню её (без ограничений по количеству!).\n"
        "Я буду каждый день проверять её цену и пришлю уведомление, как только на неё начнется <b>распродажа</b>!\n\n"
        "Доступные команды:\n"
        "/list - Посмотреть мой список желаемого\n"
        "/help - Справка по боту\n"
        "/restart - Очистить список и начать заново",
        parse_mode="HTML",
        disable_web_page_preview=True
    )

@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    await message.answer(
        "ℹ️ <b>Как работает бот:</b>\n\n"
        "1. Вы кидаете ссылку на игру в Steam (или просто её ID, например 1086940).\n"
        "2. Бот навсегда запоминает её в своей базе данных (без ограничений по памяти).\n"
        "3. Раз в сутки бот в фоновом режиме проверяет цены.\n"
        "4. Если цена стала ниже — вы получаете пуш-уведомление!\n\n"
        "Отправьте мне ссылку прямо сейчас!",
        parse_mode="HTML"
    )

@dp.message(Command("restart"))
async def cmd_restart(message: types.Message):
    await database.clear_user_items(message.from_user.id)
    await message.answer("🔄 Ваш список отслеживаемых игр полностью очищен! Бот перезагружен и готов к новой работе.\n\nОтправьте новую ссылку для отслеживания.")

@dp.message(Command("list"))
async def cmd_list(message: types.Message):
    items = await database.get_user_items(message.from_user.id)
    if not items:
        await message.answer("Ваш список желаемого пуст. Отправьте мне ссылку на игру!")
        return
        
    text = "🎮 <b>Ваш список желаемого (Wishlist):</b>\n\n"
    for idx, (platform, article, name, price) in enumerate(items, 1):
        # Если цена 0 - игра бесплатная
        price_text = f"{price} руб." if price > 0 else "Бесплатно"
        text += f"{idx}. {name}\nТекущая цена: <b>{price_text}</b>\n\n"
        
    await message.answer(text, parse_mode="HTML")

@dp.message(Command("check_now"))
async def cmd_check_now(message: types.Message):
    """Секретная команда для запуска проверки прямо сейчас."""
    await message.answer("🔄 Запускаю проверку скидок Steam (это может занять время)...")
    await check_prices()
    await message.answer("✅ Проверка завершена!")

@dp.message(F.text)
async def process_text(message: types.Message):
    user_id = message.from_user.id
    text = message.text.strip()
    
    import re
    url_match = re.search(r'(https?://[^\s]+)', text)
    if url_match:
        url = url_match.group(1)
    else:
        url = text
        
    wait_msg = await message.answer("⏳ Подключаюсь к Steam API...")
    
    data = await parser.parse_item(url)
    
    if not data:
        await wait_msg.edit_text(
            "❌ Не удалось найти игру.\n\n"
            "Убедитесь, что вы отправили правильную ссылку на магазин Steam (store.steampowered.com) или ID игры."
        )
        return
        
    # Добавляем в базу
    success = await database.add_item(user_id, data['platform'], data['article'], data['name'], data['price'])
    
    if success:
        if data['price'] == 0:
            price_text = "Бесплатно (Free to Play)"
        elif data.get('discount_percent', 0) > 0:
            price_text = f"<s>{data['initial_price']} руб.</s> <b>{data['price']} руб.</b> (-{data['discount_percent']}%) 🔥"
        else:
            price_text = f"{data['price']} руб."
            
        await wait_msg.edit_text(
            f"✅ <b>Игра успешно добавлена в Wishlist!</b>\n\n"
            f"🎮 {data['name']}\n"
            f"💰 Текущая цена: {price_text}\n\n"
            f"Я пришлю уведомление, если цена изменится!",
            parse_mode="HTML"
        )
    else:
        await wait_msg.edit_text("ℹ️ Эта игра уже есть в вашем списке.")

async def main():
    await database.init_db()
    
    # Настраиваем синюю кнопку "Меню" в Telegram
    await bot.set_my_commands([
        types.BotCommand(command="start", description="Запустить бота"),
        types.BotCommand(command="help", description="Справка по боту"),
        types.BotCommand(command="list", description="Мой список желаемого"),
        types.BotCommand(command="restart", description="Очистить список отслеживания")
    ])
    
    scheduler = AsyncIOScheduler(timezone='Europe/Moscow')
    scheduler.add_job(check_prices, 'interval', hours=24)
    scheduler.start()
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Бот остановлен.")
