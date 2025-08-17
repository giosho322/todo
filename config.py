import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

# Токен бота (берем из переменных окружения или используем значение по умолчанию)
BOT_TOKEN = os.getenv("BOT_TOKEN", "8175240246:AAFIOnblmGNZI6uh7qOTmsI1xi7HMysBxWA")

# Настройки базы данных
DATABASE_PATH = os.getenv("DATABASE_PATH", "todo_bot.db")

# Категории задач
TASK_CATEGORIES = [
    "Работа",
    "Личное",
    "Учеба",
    "Здоровье",
    "Дом",
    "Другое"
]

# Приоритеты задач
TASK_PRIORITIES = [
    "Низкий",
    "Средний",
    "Высокий",
    "Критический"
]
