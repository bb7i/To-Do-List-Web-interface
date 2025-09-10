# Инструкция по запуску To-Do приложения

## 🚀 Быстрый старт

### 1. Установка зависимостей

```bash
# Создайте виртуальное окружение
python -m venv venv

# Активируйте виртуальное окружение
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt
```

### 2. Настройка базы данных

```bash
# Примените миграции
python manage.py migrate

# Создайте суперпользователя (опционально)
python manage.py createsuperuser
```

### 3. Запуск приложения

```bash
# Запустите сервер разработки
python manage.py runserver
```

### 4. Открытие в браузере

- **Главная страница**: http://127.0.0.1:8000/
- **Админ-панель**: http://127.0.0.1:8000/admin/
- **API документация**: http://127.0.0.1:8000/api/docs/

## 🐳 Запуск с Docker

### Простой запуск
```bash
# Соберите и запустите контейнеры
docker-compose up --build

# В фоновом режиме
docker-compose up -d --build
```

### Остановка
```bash
docker-compose down
```

## 🧪 Тестирование

```bash
# Запуск всех тестов
pytest

# Запуск с покрытием кода
pytest --cov=.

# Запуск только быстрых тестов
pytest -m "not slow"
```

## 📊 Администрирование

### Создание суперпользователя
```bash
python manage.py createsuperuser
```

### Просмотр логов активности
1. Войдите в админ-панель: http://127.0.0.1:8000/admin/
2. Перейдите в раздел "User activity logs"
3. Просматривайте все действия пользователей

### Экспорт данных
- **CSV**: Нажмите кнопку "CSV" в интерфейсе
- **PDF**: Нажмите кнопку "PDF" в интерфейсе

## 🔧 Настройка для продакшена

### 1. Переменные окружения
Скопируйте `env.example` в `.env` и настройте:

```bash
cp env.example .env
```

### 2. Настройки безопасности
```python
# В settings.py
DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com']
SECRET_KEY = 'your-production-secret-key'
```

### 3. База данных PostgreSQL
```bash
# Установите PostgreSQL
# Создайте базу данных
# Обновите DATABASE_URL в .env
```

### 4. Статические файлы
```bash
python manage.py collectstatic --noinput
```

## 🐛 Решение проблем

### Ошибка "ModuleNotFoundError: No module named 'django'"
```bash
# Убедитесь, что виртуальное окружение активировано
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Переустановите зависимости
pip install -r requirements.txt
```

### Ошибка миграций
```bash
# Удалите файлы миграций (кроме __init__.py)
# Создайте новые миграции
python manage.py makemigrations
python manage.py migrate
```

### Ошибка CORS
```bash
# Убедитесь, что django-cors-headers установлен
pip install django-cors-headers
```

## 📱 Мобильная версия

Приложение полностью адаптивно и работает на:
- 📱 Смартфонах (iOS, Android)
- 📱 Планшетах
- 💻 Десктопах
- 🖥 Больших экранах

## 🌐 API Endpoints

### Аутентификация
- `POST /api/users/register/` - Регистрация
- `POST /api/users/token/` - Вход
- `POST /api/users/password/reset/` - Сброс пароля

### Задачи
- `GET /api/tasks/` - Список задач
- `POST /api/tasks/` - Создание задачи
- `PUT /api/tasks/{id}/` - Обновление задачи
- `DELETE /api/tasks/{id}/` - Удаление задачи
- `POST /api/tasks/{id}/toggle/` - Переключение статуса
- `GET /api/tasks/export_csv/` - Экспорт CSV
- `GET /api/tasks/export_pdf/` - Экспорт PDF

### Категории
- `GET /api/categories/` - Список категорий
- `POST /api/categories/` - Создание категории
- `DELETE /api/categories/{id}/` - Удаление категории

## 🎯 Функциональность

### ✅ Реализовано
- [x] Регистрация и аутентификация пользователей
- [x] Управление задачами (CRUD)
- [x] Фильтрация и сортировка задач
- [x] Приоритеты и категории
- [x] Адаптивный интерфейс
- [x] Мультиязычность (EN/RU)
- [x] Экспорт в CSV и PDF
- [x] Логирование действий
- [x] REST API с документацией
- [x] Тестирование
- [x] CI/CD pipeline
- [x] Docker контейнеризация

### 🔒 Безопасность
- [x] JWT токены
- [x] Шифрование паролей (BCrypt)
- [x] Защита от XSS и CSRF
- [x] Валидация входных данных
- [x] CORS настройки

## 📞 Поддержка

Если у вас возникли проблемы:
1. Проверьте логи в консоли браузера
2. Проверьте логи Django сервера
3. Убедитесь, что все зависимости установлены
4. Проверьте настройки базы данных

---

**Готово к использованию! 🎉**
