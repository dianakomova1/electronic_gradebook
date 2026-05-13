# Электронная зачётная книжка (Electronic Gradebook)

Полнофункциональная веб-приложение на Django для управления студенческими оценками. Поддерживает работу студентов, преподавателей и администраторов.

## 🎯 Основные возможности

### Для студентов
- 📊 Персональный дашборд с средним баллом и статусом
- ⭐ Просмотр оценок по дисциплинам и семестрам
- 📋 Фильтрация оценок по семестрам
- 👤 Управление профилем

### Для преподавателей
- 📈 Дашборд с статистикой
- ✏️ Выставление оценок студентам
- 👥 Управление группами и дисциплинами
- 📊 Аналитика по выставленным оценкам

### Общие возможности
- 🔐 JWT + Session аутентификация
- 🎨 Современный responsive дизайн (Bootstrap 5.3)
- 📱 Полная поддержка мобильных устройств
- 🔒 Role-based access control (RBAC)
- 🌍 Интернационализация (Русский язык)
- ✅ REST API (DRF)

## 🛠️ Требования

- Python 3.11+
- Django 5.1+
- PostgreSQL 12+
- pip

## 📦 Установка

### 1. Клонирование репозитория

```bash
git clone <repository_url>
cd electronic_gradebook
```

### 2. Создание виртуального окружения

```bash
# На Windows
python -m venv venv
venv\Scripts\activate

# На Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Конфигурация базы данных

Создайте `.env` файл в корневой директории проекта на основе `.env.example`:

```bash
cp .env.example .env
```

Отредактируйте `.env` для вашего окружения:

```env
DEBUG=True
SECRET_KEY=your-super-secret-key-change-this-in-production
ALLOWED_HOSTS=localhost,127.0.0.1

DATABASE_ENGINE=django.db.backends.postgresql
DATABASE_NAME=electronic_gradebook
DATABASE_USER=postgres
DATABASE_PASSWORD=your_postgres_password
DATABASE_HOST=localhost
DATABASE_PORT=5432

JWT_SECRET_KEY=your-jwt-secret-key
```

### 5. Создание базы данных

Убедитесь, что PostgreSQL запущен и создана база данных:

```bash
# В PostgreSQL
CREATE DATABASE electronic_gradebook;
```

### 6. Миграции

```bash
python manage.py migrate

python manage.py makemigrations core
```

### 7. Создание суперпользователя

```bash
python manage.py createsuperuser
```

Следуйте подсказкам для создания аккаунта администратора.

### 8. Создание тестовых данных (опционально)

```bash
# Создаёт примеры групп, дисциплин и студентов
python manage.py shell
```

Затем в Python shell:

```python
from django.contrib.auth import get_user_model
from core.models import AcademicGroup, Discipline, StudentGroup, GradeRecord

User = get_user_model()

# Создание тестового преподавателя
teacher = User.objects.create_user(
    username='teacher1',
    email='teacher@example.com',
    password='12345678',
    role='teacher',
    first_name='Иван',
    last_name='Преподавателев'
)

# Создание тестового студента
student = User.objects.create_user(
    username='student1',
    email='student@example.com',
    password='12345678',
    role='student',
    first_name='Пётр',
    last_name='Студентов'
)

# Создание группы
group = AcademicGroup.objects.create(
    name='БК-101',
    code='BK101',
    academic_year='2024-2025',
    specialization='Программирование'
)

# Создание дисциплины
discipline = Discipline.objects.create(
    name='Алгоритмы и структуры данных',
    code='ASD-101',
    semester=1,
    academic_year='2024-2025',
    hours=36,
    credits=3,
    is_exam=True
)
discipline.groups.add(group)
discipline.teachers.add(teacher)

# Добавление студента в группу
StudentGroup.objects.create(student=student, group=group)

# Выставление оценки
GradeRecord.objects.create(
    student=student,
    discipline=discipline,
    teacher=teacher,
    grade=5,
    is_exam=False
)

exit()
```

## 🚀 Запуск приложения

```bash
python manage.py runserver
```

Приложение будет доступно по адресу: **http://localhost:8000**

## 🌐 Доступ к приложению

### Основные URL

- **Главная страница**: http://localhost:8000/
- **Панель администратора**: http://localhost:8000/admin/
- **API документация**: http://localhost:8000/api/

### Тестовые аккаунты

После создания тестовых данных используйте:

- **Студент**
  - Username: `student1`
  - Password: `12345678`

- **Преподаватель**
  - Username: `teacher1`
  - Password: `12345678`

- **Администратор**
  - Username: (созданный вами)
  - Password: (созданный вами)

## 📐 Структура проекта

```
electronic_gradebook/
├── gradebook/              # Главные настройки Django
│   ├── settings.py        # Конфигурация
│   ├── urls.py           # Главные маршруты
│   ├── wsgi.py
│   └── asgi.py
├── core/                  # Основное приложение (MVC)
│   ├── models.py         # Модели данных
│   ├── views.py          # Views для рендеринга шаблонов
│   ├── forms.py          # Django формы
│   ├── admin.py          # Админ-панель
│   ├── urls.py           # URL маршруты
│   └── utils.py          # Утилиты
├── api/                  # REST API (DRF)
│   ├── views.py         # ViewSets
│   ├── serializers.py   # Serializers
│   ├── permissions.py   # Кастомные permissions
│   ├── urls.py          # API маршруты
│   └── tests.py         # API тесты
├── templates/           # HTML шаблоны
│   ├── base.html
│   ├── registration/
│   ├── student/
│   └── teacher/
├── static/             # CSS, JS, изображения
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

## 🔐 Модели данных

### CustomUser
Пользователь с ролями: студент, преподаватель, администратор

### AcademicGroup
Группа студентов (например: БК-101, МЕД-201)

### StudentGroup
Связь студента с группой

### Discipline
Дисциплина/курс с информацией о семестре, часах, кредитах

### GradeRecord
Оценка студента по дисциплине (0-5 баллов, экзамен/текущая)

## 🧪 Тестирование

```bash
# Запуск всех тестов
python manage.py test

# Запуск тестов конкретного приложения
python manage.py test core
python manage.py test api

# С показом деталей
python manage.py test --verbosity=2
```

## 📊 API Endpoints

### Аутентификация
- `POST /api/token/` - Получить JWT токены
- `POST /api/token/refresh/` - Обновить токен

### Пользователи
- `POST /api/users/register/` - Регистрация
- `GET /api/users/me/` - Профиль текущего пользователя
- `GET /api/users/{id}/statistics/` - Статистика студента

### Группы
- `GET /api/groups/` - Список групп
- `GET /api/groups/{id}/students/` - Студенты группы

### Дисциплины
- `GET /api/disciplines/` - Список дисциплин
- `GET /api/disciplines/my_disciplines/` - Дисциплины студента
- `GET /api/disciplines/teaching/` - Дисциплины преподавателя

### Оценки
- `GET /api/grades/` - Список оценок
- `GET /api/grades/my_grades/` - Оценки студента
- `POST /api/grades/` - Создать оценку (преподаватель)

## 🔒 Безопасность

- Все пароли хэшируются (PBKDF2)
- CSRF защита включена
- XSS защита включена
- SQL injection защита (ORM)
- Подробная аутентификация через JWT
- Role-based access control (RBAC)

## ⚙️ Настройка для production

Перед развёртыванием на production:

1. Установите `DEBUG=False` в `.env`
2. Установите надёжный `SECRET_KEY`
3. Настройте `ALLOWED_HOSTS`
4. Используйте SSL/TLS (HTTPS)
5. Используйте надёжную БД (PostgreSQL на production)
6. Собрите статические файлы: `python manage.py collectstatic`
7. Используйте WSGI сервер (Gunicorn, uWSGI)

## 🤝 Вклад

Для вклада в проект:

1. Создайте fork репозитория
2. Создайте ветку для вашей фичи (`git checkout -b feature/AmazingFeature`)
3. Коммитьте изменения (`git commit -m 'Add some AmazingFeature'`)
4. Пушьте в ветку (`git push origin feature/AmazingFeature`)
5. Откройте Pull Request

## 📝 Лицензия

Этот проект распространяется под лицензией MIT.

## 📞 Контакты

Для вопросов и предложений создавайте Issues в репозитории.

---

**Версия:** 1.0.0  
**Последнее обновление:** май 2024
# electronic_gradebook
# electronic_gradebook
# electronic_gradebook
