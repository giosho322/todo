# 🚀 Развертывание Telegram Todo Bot

## 📋 Предварительные требования

- Python 3.7 или выше
- Git
- Доступ к интернету
- Telegram Bot Token (получите у @BotFather)

## 🏗️ Локальное развертывание

### 1. Клонирование репозитория

```bash
git clone <url-вашего-репозитория>
cd todo-bot
```

### 2. Создание виртуального окружения (рекомендуется)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения

```bash
# Скопируйте пример файла
cp env.example .env

# Отредактируйте .env файл
# Windows
notepad .env

# Linux/Mac
nano .env
```

Добавьте в файл .env:
```env
BOT_TOKEN=ваш_токен_бота_здесь
DATABASE_PATH=todo_bot.db
ENVIRONMENT=development
```

### 5. Запуск бота

```bash
python bot.py
```

Вы должны увидеть сообщение: `🤖 Todo Bot запущен...`

## 🌐 Развертывание на сервере

### Вариант 1: VPS/Выделенный сервер

#### 1. Подключение к серверу

```bash
ssh username@your-server-ip
```

#### 2. Установка зависимостей

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip python3-venv git

# CentOS/RHEL
sudo yum install python3 python3-pip git
```

#### 3. Клонирование и настройка

```bash
git clone <url-вашего-репозитория>
cd todo-bot

# Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt

# Настройка .env
cp env.example .env
nano .env  # добавьте токен
```

#### 4. Настройка systemd для автозапуска

Создайте файл `/etc/systemd/system/todo-bot.service`:

```ini
[Unit]
Description=Telegram Todo Bot
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/home/your-username/todo-bot
ExecStart=/home/your-username/todo-bot/venv/bin/python bot.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

Активируйте сервис:

```bash
sudo systemctl daemon-reload
sudo systemctl enable todo-bot
sudo systemctl start todo-bot
sudo systemctl status todo-bot
```

### Вариант 2: Heroku

#### 1. Создание Procfile

Создайте файл `Procfile` в корне проекта:

```
worker: python bot.py
```

#### 2. Настройка переменных окружения

```bash
heroku config:set BOT_TOKEN=ваш_токен_бота
heroku config:set DATABASE_PATH=heroku.db
```

#### 3. Деплой

```bash
heroku create your-todo-bot
git push heroku main
heroku ps:scale worker=1
```

### Вариант 3: Docker

#### 1. Создание Dockerfile

Создайте файл `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "bot.py"]
```

#### 2. Создание docker-compose.yml

```yaml
version: '3.8'

services:
  todo-bot:
    build: .
    environment:
      - BOT_TOKEN=${BOT_TOKEN}
      - DATABASE_PATH=/app/todo_bot.db
    volumes:
      - ./data:/app/data
    restart: unless-stopped
```

#### 3. Запуск

```bash
docker-compose up -d
```

## 🔧 Мониторинг и логи

### Просмотр логов systemd

```bash
# Просмотр логов в реальном времени
sudo journalctl -u todo-bot -f

# Просмотр последних логов
sudo journalctl -u todo-bot -n 100
```

### Проверка статуса сервиса

```bash
sudo systemctl status todo-bot
```

### Перезапуск сервиса

```bash
sudo systemctl restart todo-bot
```

## 🚨 Устранение неполадок

### Бот не отвечает

1. Проверьте статус сервиса: `sudo systemctl status todo-bot`
2. Проверьте логи: `sudo journalctl -u todo-bot -n 50`
3. Убедитесь, что токен правильный
4. Проверьте доступ к интернету

### Ошибки с базой данных

1. Проверьте права доступа к файлу базы данных
2. Убедитесь, что у пользователя есть права на запись в папку
3. Проверьте свободное место на диске

### Проблемы с зависимостями

1. Активируйте виртуальное окружение: `source venv/bin/activate`
2. Обновите pip: `pip install --upgrade pip`
3. Переустановите зависимости: `pip install -r requirements.txt`

## 📊 Обновление бота

### Автоматическое обновление

Создайте скрипт `update.sh`:

```bash
#!/bin/bash
cd /home/your-username/todo-bot
git pull origin main
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart todo-bot
```

Сделайте его исполняемым:

```bash
chmod +x update.sh
```

### Ручное обновление

```bash
cd /path/to/todo-bot
git pull origin main
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart todo-bot
```

## 🔒 Безопасность

### Рекомендации

1. **Никогда не коммитьте** файл .env в Git
2. Используйте **сильные пароли** для сервера
3. Настройте **firewall** на сервере
4. Регулярно **обновляйте** систему
5. Используйте **SSH ключи** вместо паролей
6. Ограничьте доступ к серверу только **необходимыми портами**

### Мониторинг безопасности

```bash
# Проверка открытых портов
sudo netstat -tulpn

# Проверка активных соединений
sudo ss -tulpn

# Проверка логов авторизации
sudo journalctl -f | grep "Failed password"
```

## 📞 Поддержка

При возникновении проблем:

1. Проверьте логи: `sudo journalctl -u todo-bot -n 100`
2. Убедитесь, что все зависимости установлены
3. Проверьте настройки .env файла
4. Убедитесь, что токен бота действителен
5. Проверьте доступ к интернету

---

**Успешного развертывания! 🎉**
