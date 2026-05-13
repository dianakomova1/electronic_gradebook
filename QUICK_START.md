# ⚡ БЫСТРЫЙ СТАРТ (5 МИНУТ)

## Шаг за шагом

### 1️⃣ Активация окружения (Windows)

```powershell
venv\Scripts\activate
```

Linux/macOS:
```bash
source venv/bin/activate
```

### 2️⃣ Установка зависимостей

```powershell
pip install -r requirements.txt
```

### 3️⃣ Копирование .env

```powershell
copy .env.example .env
```

Отредактируйте `.env` по необходимости.

### 4️⃣ Миграции

```powershell
python manage.py migrate
```

### 5️⃣ Администратор

```powershell
python manage.py createsuperuser
```

Username: `admin`  
Email: `admin@example.com`  
Password: `admin12345`

### 6️⃣ Тестовые данные

```powershell
python manage.py generate_testdata
```

### 7️⃣ ЗАПУСК! 🚀

```powershell
python manage.py runserver
```

Откройте: http://localhost:8000

---

## 📊 Это все?

ДА! Приложение готово к использованию.

### Вход:

| Кто | Username | Password |
|-----|----------|----------|
| 👨‍💼 Admin | admin | admin12345 |
| 👨‍🎓 Студент | student1 | 12345678 |
| 👨‍🏫 Преподаватель | teacher1 | 12345678 |

---

## 🔗 Основные ссылки

- **Главная**: http://localhost:8000/
- **Админ**: http://localhost:8000/admin/
- **API**: http://localhost:8000/api/
- **Логин**: http://localhost:8000/login/
- **Регистрация**: http://localhost:8000/register/

---

## ⚠️ Если ошибка

### PostgreSQL не установлен?

Используйте SQLite вместо этого. Отредактируйте `.env`:

```env
DATABASE_ENGINE=django.db.backends.sqlite3
DATABASE_NAME=db.sqlite3
```

Потом снова запустите миграции:

```powershell
python manage.py migrate
```

### Порт 8000 занят?

```powershell
python manage.py runserver 8001
```

### Другие проблемы?

Смотрите `SETUP_INSTRUCTIONS.md` для подробной помощи.

---

## 📚 Что дальше?

1. Войдите как студент `student1` и посмотрите оценки
2. Войдите как преподаватель `teacher1` и выставьте оценку
3. Войдите в админ-панель и создайте новую дисциплину
4. Исследуйте API на http://localhost:8000/api/

**Готово! Проект работает! 🎉**
