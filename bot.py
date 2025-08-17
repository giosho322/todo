import logging
import datetime
from telegram import Update, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes, ConversationHandler
from database import TodoDatabase
from keyboards import *
from config import BOT_TOKEN

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Состояния для создания задачи
TITLE, DESCRIPTION, CATEGORY, PRIORITY, DUE_DATE = range(5)

# Инициализация базы данных
db = TodoDatabase()

# Хранение временных данных пользователей
user_data = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user = update.effective_user
    user_id = user.id
    
    # Добавляем пользователя в базу данных
    db.add_user(user_id, user.username, user.first_name, user.last_name)
    
    welcome_text = f"""
🎯 Добро пожаловать в Todo Bot, {user.first_name}!

Я помогу вам организовать ваши задачи и не забыть о важных делах.

📋 Что я умею:
• Создавать задачи с категориями и приоритетами
• Отслеживать дедлайны
• Показывать статистику выполнения
• Помогать с организацией времени

Выберите действие из меню ниже:
"""
    
    await update.message.reply_text(
        welcome_text,
        reply_markup=get_main_menu_keyboard()
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_text = """
📚 Справка по использованию Todo Bot

🔹 Основные команды:
/start - Запуск бота
/help - Показать эту справку
/tasks - Показать ваши задачи
/stats - Показать статистику

🔹 Как создать задачу:
1. Нажмите "📝 Создать задачу"
2. Введите название задачи
3. Добавьте описание (необязательно)
4. Выберите категорию
5. Установите приоритет
6. Укажите дедлайн (необязательно)

🔹 Управление задачами:
• ✅ Выполнить - отметить задачу как выполненную
• ✏️ Редактировать - изменить параметры задачи
• 🗑️ Удалить - удалить задачу

🔹 Приоритеты:
🔴 Критический - самые важные задачи
🟠 Высокий - важные задачи
🟡 Средний - обычные задачи
🟢 Низкий - не срочные задачи
"""
    
    await update.message.reply_text(
        help_text,
        reply_markup=get_back_keyboard()
    )

async def main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать главное меню"""
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        "🎯 Главное меню Todo Bot\n\nВыберите действие:",
        reply_markup=get_main_menu_keyboard()
    )

async def create_task_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начать создание задачи"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    user_data[user_id] = {'creating_task': True}
    
    await query.edit_message_text(
        "📝 Создание новой задачи\n\nВведите название задачи:",
        reply_markup=get_back_keyboard()
    )
    
    return TITLE

async def task_title(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка названия задачи"""
    user_id = update.message.from_user.id
    
    if user_id not in user_data or not user_data[user_id].get('creating_task'):
        await update.message.reply_text(
            "❌ Ошибка. Начните создание задачи заново.",
            reply_markup=get_main_menu_keyboard()
        )
        return ConversationHandler.END
    
    user_data[user_id]['title'] = update.message.text
    
    await update.message.reply_text(
        "📝 Введите описание задачи (или отправьте '-' для пропуска):",
        reply_markup=get_back_keyboard()
    )
    
    return DESCRIPTION

async def task_description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка описания задачи"""
    user_id = update.message.from_user.id
    
    description = update.message.text
    if description == '-':
        description = None
    
    user_data[user_id]['description'] = description
    
    await update.message.reply_text(
        "📂 Выберите категорию задачи:",
        reply_markup=get_categories_keyboard()
    )
    
    return CATEGORY

async def task_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора категории"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    category = query.data.replace('category_', '')
    
    if category == '❌ Отмена':
        del user_data[user_id]
        await query.edit_message_text(
            "❌ Создание задачи отменено.",
            reply_markup=get_main_menu_keyboard()
        )
        return ConversationHandler.END
    
    user_data[user_id]['category'] = category
    
    await query.edit_message_text(
        f"📂 Категория: {category}\n\n🎯 Выберите приоритет задачи:",
        reply_markup=get_priorities_keyboard()
    )
    
    return PRIORITY

async def task_priority(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора приоритета"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    priority = query.data.replace('priority_', '')
    
    if priority == '❌ Отмена':
        del user_data[user_id]
        await query.edit_message_text(
            "❌ Создание задачи отменено.",
            reply_markup=get_main_menu_keyboard()
        )
        return ConversationHandler.END
    
    user_data[user_id]['priority'] = priority
    
    await query.edit_message_text(
        f"🎯 Приоритет: {priority}\n\n⏰ Введите дедлайн:\n• Только дата: ДД.ММ.ГГГГ (например: 22.09.2025)\n• Дата и время: ДД.ММ.ГГГГ ЧЧ:ММ (например: 22.09.2025 15:30)\n• Или отправьте '-' для пропуска:",
        reply_markup=get_back_keyboard()
    )
    
    return DUE_DATE

async def task_due_date(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка дедлайна задачи"""
    user_id = update.message.from_user.id
    
    due_date_text = update.message.text
    
    if due_date_text == '-':
        due_date = None
    else:
        try:
            # Пробуем разные форматы даты
            if len(due_date_text.split()) == 1:
                # Только дата: ДД.ММ.ГГГГ
                due_date = datetime.datetime.strptime(due_date_text, "%d.%m.%Y")
                # Устанавливаем время на 23:59 для дат без времени
                due_date = due_date.replace(hour=23, minute=59)
            else:
                # Дата и время: ДД.ММ.ГГГГ ЧЧ:ММ
                due_date = datetime.datetime.strptime(due_date_text, "%d.%m.%Y %H:%M")
            
            due_date = due_date.isoformat()
        except ValueError:
            await update.message.reply_text(
                "❌ Неверный формат даты. Используйте:\n• Только дата: ДД.ММ.ГГГГ (например: 22.09.2025)\n• Дата и время: ДД.ММ.ГГГГ ЧЧ:ММ (например: 22.09.2025 15:30)\n\nПопробуйте еще раз или отправьте '-' для пропуска:",
                reply_markup=get_back_keyboard()
            )
            return DUE_DATE
    
    # Создаем задачу в базе данных
    task_data = user_data[user_id]
    task_id = db.add_task(
        user_id=user_id,
        title=task_data['title'],
        description=task_data['description'],
        category=task_data['category'],
        priority=task_data['priority'],
        due_date=due_date
    )
    
    # Формируем сообщение о созданной задаче
    priority_emoji = {
        'Критический': '🔴',
        'Высокий': '🟠',
        'Средний': '🟡',
        'Низкий': '🟢'
    }.get(task_data['priority'], '⚪')
    
    success_text = f"""
✅ Задача успешно создана!

📝 Название: {task_data['title']}
📂 Категория: {task_data['category']}
🎯 Приоритет: {priority_emoji} {task_data['priority']}
"""
    
    if task_data['description']:
        success_text += f"📄 Описание: {task_data['description']}\n"
    
    if due_date:
        due_date_obj = datetime.datetime.fromisoformat(due_date)
        formatted_date = due_date_obj.strftime("%d.%m.%Y %H:%M")
        success_text += f"⏰ Дедлайн: {formatted_date}\n"
    
    success_text += f"\n🆔 ID задачи: {task_id}"
    
    # Очищаем временные данные
    del user_data[user_id]
    
    await update.message.reply_text(
        success_text,
        reply_markup=get_main_menu_keyboard()
    )
    
    return ConversationHandler.END

async def show_my_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать активные задачи пользователя"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    tasks = db.get_user_tasks(user_id, 'active')
    
    if not tasks:
        await query.edit_message_text(
            "📋 У вас пока нет активных задач.\n\nСоздайте первую задачу!",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    # Показываем первую страницу задач
    await show_tasks_page(query, tasks, 0)

async def show_tasks_page(query, tasks, page):
    """Показать страницу задач"""
    items_per_page = 5
    start_idx = page * items_per_page
    end_idx = start_idx + items_per_page
    current_tasks = tasks[start_idx:end_idx]
    
    page_text = f"📋 Ваши активные задачи (страница {page + 1})\n\n"
    
    for i, task in enumerate(current_tasks, start_idx + 1):
        priority_emoji = {
            'Критический': '🔴',
            'Высокий': '🟠',
            'Средний': '🟡',
            'Низкий': '🟢'
        }.get(task['priority'], '⚪')
        
        page_text += f"{i}. {priority_emoji} {task['title']}\n"
        page_text += f"   📂 {task['category']} | 🎯 {task['priority']}\n"
        
        if task['due_date']:
            due_date = task['due_date'].strftime("%d.%m.%Y %H:%M")
            page_text += f"   ⏰ Дедлайн: {due_date}\n"
        
        page_text += "\n"
    
    total_pages = (len(tasks) + items_per_page - 1) // items_per_page
    if total_pages > 1:
        page_text += f"Страница {page + 1} из {total_pages}\n\n"
    
    await query.edit_message_text(
        page_text,
        reply_markup=get_tasks_list_keyboard(tasks, page)
    )

async def show_completed_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать выполненные задачи"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    tasks = db.get_user_tasks(user_id, 'completed')
    
    if not tasks:
        await query.edit_message_text(
            "✅ У вас пока нет выполненных задач.",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    completed_text = "✅ Ваши выполненные задачи:\n\n"
    
    for i, task in enumerate(tasks, 1):
        completed_text += f"{i}. {task['title']}\n"
        completed_text += f"   📂 {task['category']} | 🎯 {task['priority']}\n"
        if task['due_date']:
            due_date = task['due_date'].strftime("%d.%m.%Y %H:%M")
            completed_text += f"   ⏰ Дедлайн был: {due_date}\n"
        completed_text += "\n"
    
    await query.edit_message_text(
        completed_text,
        reply_markup=get_main_menu_keyboard()
    )

async def show_overdue_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать просроченные задачи"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    tasks = db.get_overdue_tasks(user_id)
    
    if not tasks:
        await query.edit_message_text(
            "⏰ У вас нет просроченных задач. Отлично!",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    overdue_text = "⏰ Просроченные задачи:\n\n"
    
    for i, task in enumerate(tasks, 1):
        overdue_text += f"{i}. {task['title']}\n"
        overdue_text += f"   📂 {task['category']} | 🎯 {task['priority']}\n"
        if task['due_date']:
            due_date = task['due_date'].strftime("%d.%m.%Y %H:%M")
            overdue_text += f"   ⏰ Просрочено: {due_date}\n"
        overdue_text += "\n"
    
    await query.edit_message_text(
        overdue_text,
        reply_markup=get_main_menu_keyboard()
    )

async def show_statistics(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать статистику пользователя"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    stats = db.get_task_statistics(user_id)
    
    stats_text = f"""
📊 Ваша статистика:

📋 Всего задач: {stats['total']}
🔄 Активных задач: {stats['active']}
✅ Выполненных задач: {stats['completed']}
⏰ Просроченных задач: {stats['overdue']}

"""
    
    if stats['total'] > 0:
        completion_rate = (stats['completed'] / stats['total']) * 100
        stats_text += f"📈 Процент выполнения: {completion_rate:.1f}%"
    
    await query.edit_message_text(
        stats_text,
        reply_markup=get_main_menu_keyboard()
    )

async def show_task_details(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать детали конкретной задачи"""
    query = update.callback_query
    await query.answer()
    
    task_id = int(query.data.replace('task_', ''))
    task = db.get_task(task_id)
    
    if not task:
        await query.edit_message_text(
            "❌ Задача не найдена.",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    priority_emoji = {
        'Критический': '🔴',
        'Высокий': '🟠',
        'Средний': '🟡',
        'Низкий': '🟢'
    }.get(task['priority'], '⚪')
    
    task_text = f"""
📝 Детали задачи #{task['id']}

📋 Название: {task['title']}
📂 Категория: {task['category']}
🎯 Приоритет: {priority_emoji} {task['priority']}
📊 Статус: {'✅ Выполнена' if task['status'] == 'completed' else '🔄 Активна'}
📅 Создана: {task['created_at'].strftime("%d.%m.%Y %H:%M")}
"""
    
    if task['description']:
        task_text += f"📄 Описание: {task['description']}\n"
    
    if task['due_date']:
        due_date = task['due_date'].strftime("%d.%m.%Y %H:%M")
        task_text += f"⏰ Дедлайн: {due_date}\n"
    
    await query.edit_message_text(
        task_text,
        reply_markup=get_task_actions_keyboard(task_id)
    )

async def complete_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отметить задачу как выполненную"""
    query = update.callback_query
    await query.answer()
    
    task_id = int(query.data.replace('complete_', ''))
    db.update_task_status(task_id, 'completed')
    
    await query.edit_message_text(
        "✅ Задача отмечена как выполненная!",
        reply_markup=get_main_menu_keyboard()
    )

async def delete_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать подтверждение удаления задачи"""
    query = update.callback_query
    await query.answer()
    
    task_id = int(query.data.replace('delete_', ''))
    task = db.get_task(task_id)
    
    if not task:
        await query.edit_message_text(
            "❌ Задача не найдена.",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    await query.edit_message_text(
        f"🗑️ Вы уверены, что хотите удалить задачу?\n\n📝 {task['title']}",
        reply_markup=get_confirm_delete_keyboard(task_id)
    )

async def confirm_delete_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Подтвердить удаление задачи"""
    query = update.callback_query
    await query.answer()
    
    task_id = int(query.data.replace('confirm_delete_', ''))
    db.delete_task(task_id)
    
    await query.edit_message_text(
        "🗑️ Задача успешно удалена!",
        reply_markup=get_main_menu_keyboard()
    )

async def handle_pagination(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка пагинации списка задач"""
    query = update.callback_query
    await query.answer()
    
    page = int(query.data.replace('page_', ''))
    user_id = query.from_user.id
    tasks = db.get_user_tasks(user_id, 'active')
    
    await show_tasks_page(query, tasks, page)

async def cancel_operation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отмена операции"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    if user_id in user_data:
        del user_data[user_id]
    
    await query.edit_message_text(
        "❌ Операция отменена.",
        reply_markup=get_main_menu_keyboard()
    )

def main():
    """Основная функция запуска бота"""
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Обработчик создания задачи
    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(create_task_start, pattern="^create_task$")],
        states={
            TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, task_title)],
            DESCRIPTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, task_description)],
            CATEGORY: [CallbackQueryHandler(task_category, pattern="^category_")],
            PRIORITY: [CallbackQueryHandler(task_priority, pattern="^priority_")],
            DUE_DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, task_due_date)],
        },
        fallbacks=[
            CallbackQueryHandler(cancel_operation, pattern="^cancel$"),
            CallbackQueryHandler(main_menu, pattern="^main_menu$")
        ],
    )
    
    # Добавляем обработчики
    application.add_handler(conv_handler)
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    
    # Обработчики callback'ов
    application.add_handler(CallbackQueryHandler(main_menu, pattern="^main_menu$"))
    application.add_handler(CallbackQueryHandler(show_my_tasks, pattern="^my_tasks$"))
    application.add_handler(CallbackQueryHandler(show_completed_tasks, pattern="^completed_tasks$"))
    application.add_handler(CallbackQueryHandler(show_overdue_tasks, pattern="^overdue_tasks$"))
    application.add_handler(CallbackQueryHandler(show_statistics, pattern="^statistics$"))
    application.add_handler(CallbackQueryHandler(show_task_details, pattern="^task_"))
    application.add_handler(CallbackQueryHandler(complete_task, pattern="^complete_"))
    application.add_handler(CallbackQueryHandler(delete_task, pattern="^delete_"))
    application.add_handler(CallbackQueryHandler(confirm_delete_task, pattern="^confirm_delete_"))
    application.add_handler(CallbackQueryHandler(handle_pagination, pattern="^page_"))
    application.add_handler(CallbackQueryHandler(cancel_operation, pattern="^cancel$"))
    
    # Запускаем бота
    print("🤖 Todo Bot запущен...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
