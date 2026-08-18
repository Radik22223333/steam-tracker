<h1 align="center">🎮 Steam Price Tracker Bot</h1>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Aiogram-3.4.1-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white"/>
  <img src="https://img.shields.io/badge/Steam_API-Official-171A21?style=for-the-badge&logo=steam&logoColor=white"/>
  <img src="https://img.shields.io/badge/SQLite-Database-07405E?style=for-the-badge&logo=sqlite&logoColor=white"/>
</p>

<p align="center">
  Асинхронный Telegram-бот, который позволяет <strong>отслеживать цены на игры и ловить скидки</strong> в Steam.<br>
  Работает через официальное API без риска блокировок. Сохраняет ваш персональный Wishlist и присылает уведомления о снижении цены.
</p>

---

## ✨ Возможности

| Функция | Описание |
|---|---|
| 🔍 **Парсинг по ссылке** | Отправьте боту ссылку на игру, и он добавит её в ваш список |
| 🔄 **Фоновые проверки** | Автоматическая сверка цен раз в сутки (через `apscheduler`) |
| 🔔 **Умные уведомления** | Бот пишет вам в личку *только* если на игру началась распродажа |
| 🗄 **База данных** | Безопасное хранение пользовательских ссылок через `aiosqlite` |
| ⚡ **Official API** | Прямые запросы к `store.steampowered.com/api` (мгновенный ответ) |

## 🛠 Стек технологий

- **[Python 3.12](https://www.python.org/)** — основа проекта
- **[Aiogram 3.4.1](https://docs.aiogram.dev/)** — современный асинхронный фреймворк для Telegram-ботов
- **[AIOHTTP](https://docs.aiohttp.org/)** — для асинхронных HTTP запросов к Steam API
- **[Aiosqlite](https://github.com/omnilib/aiosqlite)** — асинхронная работа с локальной БД
- **[APScheduler](https://apscheduler.readthedocs.io/)** — планировщик фоновых задач (Cron/Interval)

## 🚀 Как запустить у себя

### 1. Подготовка
Убедитесь, что у вас установлен Python 3.12+.
Склонируйте репозиторий:
```bash
git clone https://github.com/Radik22223333/steam-tracker.git
cd steam-tracker
```

### 2. Зависимости и токены
Установите библиотеки:
```bash
pip install -r requirements.txt
```
Создайте файл `.env` (или переименуйте `.env.example`) и добавьте токен вашего бота от [@BotFather](https://t.me/BotFather):
```env
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrSTUvwxYZ
```

### 3. Запуск
Для пользователей Windows достаточно запустить скрипт-помощник:
```bash
start.bat
```
Или запустите вручную через Python:
```bash
python bot.py
```

## 📋 Основные команды бота

- `/start` — Запуск бота и создание профиля в БД
- `/list` — Посмотреть свой текущий список отслеживаемых игр (Wishlist)
- `/check_now` — Принудительно запустить проверку цен на все игры (вне расписания)
- *Отправить ссылку* — Добавить новую игру в отслеживание

---

> 💡 **Архитектурное решение:** За счет использования официального API Steam вместо парсинга HTML, бот не требует прокси-серверов и не страдает от капчи Cloudflare.
