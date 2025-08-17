import sqlite3
import datetime
from typing import List, Dict, Optional, Tuple
from config import DATABASE_PATH

class TodoDatabase:
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.init_database()
    
    def init_database(self):
        """Инициализация базы данных и создание таблиц"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Таблица пользователей
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Таблица задач
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    title TEXT NOT NULL,
                    description TEXT,
                    category TEXT,
                    priority TEXT,
                    status TEXT DEFAULT 'active',
                    due_date TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
            
            conn.commit()
    
    def add_user(self, user_id: int, username: str = None, first_name: str = None, last_name: str = None):
        """Добавление нового пользователя"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO users (user_id, username, first_name, last_name)
                VALUES (?, ?, ?, ?)
            ''', (user_id, username, first_name, last_name))
            conn.commit()
    
    def add_task(self, user_id: int, title: str, description: str = None, 
                 category: str = None, priority: str = None, due_date: str = None) -> int:
        """Добавление новой задачи"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO tasks (user_id, title, description, category, priority, due_date)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, title, description, category, priority, due_date))
            conn.commit()
            return cursor.lastrowid
    
    def get_user_tasks(self, user_id: int, status: str = 'active') -> List[Dict]:
        """Получение задач пользователя"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, title, description, category, priority, status, due_date, created_at
                FROM tasks 
                WHERE user_id = ? AND status = ?
                ORDER BY 
                    CASE priority
                        WHEN 'Критический' THEN 1
                        WHEN 'Высокий' THEN 2
                        WHEN 'Средний' THEN 3
                        WHEN 'Низкий' THEN 4
                        ELSE 5
                    END,
                    due_date ASC,
                    created_at ASC
            ''', (user_id, status))
            
            columns = [description[0] for description in cursor.description]
            tasks = []
            for row in cursor.fetchall():
                task = dict(zip(columns, row))
                if task['due_date']:
                    task['due_date'] = datetime.datetime.fromisoformat(task['due_date'])
                if task['created_at']:
                    task['created_at'] = datetime.datetime.fromisoformat(task['created_at'])
                tasks.append(task)
            
            return tasks
    
    def get_task(self, task_id: int) -> Optional[Dict]:
        """Получение конкретной задачи"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, user_id, title, description, category, priority, status, due_date, created_at
                FROM tasks 
                WHERE id = ?
            ''', (task_id,))
            
            row = cursor.fetchone()
            if row:
                columns = [description[0] for description in cursor.description]
                task = dict(zip(columns, row))
                if task['due_date']:
                    task['due_date'] = datetime.datetime.fromisoformat(task['due_date'])
                if task['created_at']:
                    task['created_at'] = datetime.datetime.fromisoformat(task['created_at'])
                return task
            return None
    
    def update_task_status(self, task_id: int, status: str):
        """Обновление статуса задачи"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            completed_at = datetime.datetime.now().isoformat() if status == 'completed' else None
            cursor.execute('''
                UPDATE tasks 
                SET status = ?, completed_at = ?
                WHERE id = ?
            ''', (status, completed_at, task_id))
            conn.commit()
    
    def delete_task(self, task_id: int):
        """Удаление задачи"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
            conn.commit()
    
    def get_overdue_tasks(self, user_id: int) -> List[Dict]:
        """Получение просроченных задач"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            now = datetime.datetime.now().isoformat()
            cursor.execute('''
                SELECT id, title, description, category, priority, due_date
                FROM tasks 
                WHERE user_id = ? AND status = 'active' AND due_date < ?
                ORDER BY due_date ASC
            ''', (user_id, now))
            
            columns = [description[0] for description in cursor.description]
            tasks = []
            for row in cursor.fetchall():
                task = dict(zip(columns, row))
                if task['due_date']:
                    task['due_date'] = datetime.datetime.fromisoformat(task['due_date'])
                tasks.append(task)
            
            return tasks
    
    def get_task_statistics(self, user_id: int) -> Dict:
        """Получение статистики по задачам пользователя"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Общее количество задач
            cursor.execute('SELECT COUNT(*) FROM tasks WHERE user_id = ?', (user_id,))
            total_tasks = cursor.fetchone()[0]
            
            # Активные задачи
            cursor.execute('SELECT COUNT(*) FROM tasks WHERE user_id = ? AND status = "active"', (user_id,))
            active_tasks = cursor.fetchone()[0]
            
            # Выполненные задачи
            cursor.execute('SELECT COUNT(*) FROM tasks WHERE user_id = ? AND status = "completed"', (user_id,))
            completed_tasks = cursor.fetchone()[0]
            
            # Просроченные задачи
            now = datetime.datetime.now().isoformat()
            cursor.execute('''
                SELECT COUNT(*) FROM tasks 
                WHERE user_id = ? AND status = "active" AND due_date < ?
            ''', (user_id, now))
            overdue_tasks = cursor.fetchone()[0]
            
            return {
                'total': total_tasks,
                'active': active_tasks,
                'completed': completed_tasks,
                'overdue': overdue_tasks
            }
