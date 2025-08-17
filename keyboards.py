from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from config import TASK_CATEGORIES, TASK_PRIORITIES

def get_main_menu_keyboard():
    """Главное меню бота"""
    keyboard = [
        [InlineKeyboardButton("📝 Создать задачу", callback_data="create_task")],
        [InlineKeyboardButton("📋 Мои задачи", callback_data="my_tasks")],
        [InlineKeyboardButton("✅ Выполненные", callback_data="completed_tasks")],
        [InlineKeyboardButton("⏰ Просроченные", callback_data="overdue_tasks")],
        [InlineKeyboardButton("📊 Статистика", callback_data="statistics")],
        [InlineKeyboardButton("🔙 Главное меню", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_categories_keyboard():
    """Клавиатура выбора категории"""
    keyboard = []
    for category in TASK_CATEGORIES:
        keyboard.append([InlineKeyboardButton(category, callback_data=f"category_{category}")])
    keyboard.append([InlineKeyboardButton("❌ Отмена", callback_data="cancel")])
    return InlineKeyboardMarkup(keyboard)

def get_priorities_keyboard():
    """Клавиатура выбора приоритета"""
    keyboard = []
    for priority in TASK_PRIORITIES:
        keyboard.append([InlineKeyboardButton(priority, callback_data=f"priority_{priority}")])
    keyboard.append([InlineKeyboardButton("❌ Отмена", callback_data="cancel")])
    return InlineKeyboardMarkup(keyboard)

def get_task_actions_keyboard(task_id: int):
    """Клавиатура действий с задачей"""
    keyboard = [
        [InlineKeyboardButton("✅ Выполнить", callback_data=f"complete_{task_id}")],
        [InlineKeyboardButton("✏️ Редактировать", callback_data=f"edit_{task_id}")],
        [InlineKeyboardButton("🗑️ Удалить", callback_data=f"delete_{task_id}")],
        [InlineKeyboardButton("🔙 Назад", callback_data="my_tasks")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_confirm_delete_keyboard(task_id: int):
    """Клавиатура подтверждения удаления"""
    keyboard = [
        [InlineKeyboardButton("🗑️ Да, удалить", callback_data=f"confirm_delete_{task_id}")],
        [InlineKeyboardButton("❌ Отмена", callback_data=f"cancel")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_back_keyboard():
    """Простая клавиатура с кнопкой назад"""
    keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="main_menu")]]
    return InlineKeyboardMarkup(keyboard)

def get_tasks_list_keyboard(tasks: list, page: int = 0, items_per_page: int = 5):
    """Клавиатура для списка задач с пагинацией"""
    keyboard = []
    
    start_idx = page * items_per_page
    end_idx = start_idx + items_per_page
    current_tasks = tasks[start_idx:end_idx]
    
    for task in current_tasks:
        # Сокращаем название задачи для кнопки
        title = task['title'][:30] + "..." if len(task['title']) > 30 else task['title']
        priority_emoji = {
            'Критический': '🔴',
            'Высокий': '🟠',
            'Средний': '🟡',
            'Низкий': '🟢'
        }.get(task['priority'], '⚪')
        
        button_text = f"{priority_emoji} {title}"
        keyboard.append([InlineKeyboardButton(button_text, callback_data=f"task_{task['id']}")])
    
    # Навигация по страницам
    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton("⬅️", callback_data=f"page_{page-1}"))
    
    if end_idx < len(tasks):
        nav_buttons.append(InlineKeyboardButton("➡️", callback_data=f"page_{page+1}"))
    
    if nav_buttons:
        keyboard.append(nav_buttons)
    
    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="main_menu")])
    return InlineKeyboardMarkup(keyboard)
