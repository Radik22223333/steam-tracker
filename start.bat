@echo off
chcp 65001 > nul
echo Устанавливаем библиотеки...
pip install -r requirements.txt
echo Запускаем парсер-бота Wildberries...
"C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe" bot.py
pause
