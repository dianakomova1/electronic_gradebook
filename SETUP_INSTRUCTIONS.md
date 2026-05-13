# ИНСТРУКЦИЯ ПО ЗАПУСКУ НА WINDOWS И LINUX

## 🪟 ДЛЯ WINDOWS

### Шаг 1: Подготовка окружения

Откройте **PowerShell** или **CMD** и перейдите в папку проекта:

```powershell
cd "C:\Users\is200\OneDrive\Рабочий стол\крбэкдиана\electronic_gradebook"
```

### Шаг 2: Создание виртуального окружения

```powershell
python -m venv venv
venv\Scripts\activate
```

После активации ваша командная строка должна начинаться с `(venv)`.

### Шаг 3: Установка зависимостей

```powershell
pip install -r requirements.txt
```

### Шаг 4: Конфигурация базы данных

#### Вариант 1: PostgreSQL (рекомендуется)

1. **Установите PostgreSQL** (если еще не установлен):
   - Скачайте с https://www.postgresql.org/download/windows/
   - При установке запомните пароль администратора (обычно `postgres`)
   - Выберите port **5432** (по умолчанию)

2. **Создайте базу данных**:
   - Откройте **pgAdmin** (идет в комплекте с PostgreSQL)
   - Или используйте командную строку PostgreSQL:
   
   ```powershell
   # Откройте SQL Shell (psql)
   # Или введите в PowerShell:
   psql -U postgres
   
   # В psql выполните:
   CREATE DATABASE electronic_gradebook;
   \q
   ```

3. **Создайте файл .env**:
   ```powershell
   copy .env.example .env
   ```

4. **Отредактируйте .env** (откройте в Notepad/VSCode):
   ```env
   DEBUG=True
   SECRET_KEY=your-super-secret-key-change-this
   ALLOWED_HOSTS=localhost,127.0.0.1

   DATABASE_ENGINE=django.db.backends.postgresql
   DATABASE_NAME=electronic_gradebook
   DATABASE_USER=postgres
   DATABASE_PASSWORD=postgres
   DATABASE_HOST=localhost
   DATABASE_PORT=5432

   JWT_SECRET_KEY=your-jwt-secret-key
   ```

#### Вариант 2: SQLite (быстро для тестирования)

Если PostgreSQL не установлен, используйте SQLite:

```powershell
# Создайте .env файл
copy .env.example .env
```

Отредактируйте .env так:

```env
DEBUG=True
SECRET_KEY=your-super-secret-key-change-this
ALLOWED_HOSTS=localhost,127.0.0.1

DATABASE_ENGINE=django.db.backends.sqlite3
DATABASE_NAME=db.sqlite3

JWT_SECRET_KEY=your-jwt-secret-key
```

### Шаг 5: Применение миграций

```powershell
python manage.py migrate
```

Вы должны увидеть много операций с зеленью ✓.

### Шаг 6: Создание администратора

```powershell
python manage.py createsuperuser
```

Следуйте подсказкам:
- Username: `admin`
- Email: `admin@example.com`
- Password: `admin12345`
- Retype password: `admin12345`

### Шаг 7: Создание тестовых данных

```powershell
python manage.py generate_testdata
```

Это создаст студентов, преподавателей, группы и оценки.

### Шаг 8: Запуск сервера

```powershell
python manage.py runserver
```

Вы должны увидеть:

```
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

### Шаг 9: Доступ к приложению

Откройте браузер и перейдите:

- **Главная**: http://localhost:8000
- **Админ-панель**: http://localhost:8000/admin
- **API**: http://localhost:8000/api

### 📝 Тестовые аккаунты

| Роль | Username | Password |
|------|----------|----------|
| Администратор | admin | admin12345 |
| Студент | student1 | 12345678 |
| Преподаватель | teacher1 | 12345678 |

---

## 🐧 ДЛЯ LINUX/macOS

### Шаг 1: Подготовка окружения

```bash
cd ~/path/to/electronic_gradebook
```

### Шаг 2: Создание виртуального окружения

```bash
python3 -m venv venv
source venv/bin/activate
```

### Шаг 3: Установка зависимостей

```bash
pip install -r requirements.txt
```

### Шаг 4: Конфигурация базы данных

#### Для PostgreSQL:

```bash
# Установка PostgreSQL (если нужно)
# На Ubuntu/Debian:
sudo apt-get install postgresql postgresql-contrib
sudo apt-get install libpq-dev

# На macOS:
brew install postgresql

# Создание базы данных
sudo -u postgres psql
CREATE DATABASE electronic_gradebook;
\q
```

Создайте `.env` файл:

```bash
cp .env.example .env
```

Отредактируйте `.env`:

```env
DEBUG=True
SECRET_KEY=your-super-secret-key-change-this
ALLOWED_HOSTS=localhost,127.0.0.1

DATABASE_ENGINE=django.db.backends.postgresql
DATABASE_NAME=electronic_gradebook
DATABASE_USER=postgres
DATABASE_PASSWORD=postgres
DATABASE_HOST=localhost
DATABASE_PORT=5432

JWT_SECRET_KEY=your-jwt-secret-key
```

### Шаг 5: Миграции и данные

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py generate_testdata
```

### Шаг 6: Запуск

```bash
python manage.py runserver
```

---

## 🔧 Решение проблем

### Ошибка: "ModuleNotFoundError: No module named 'psycopg2'"

**Решение для Windows:**
```powershell
pip install psycopg2-binary
```

### Ошибка: "django.db.utils.OperationalError could not connect to database"

Проверьте:
1. PostgreSQL запущен?
2. Параметры в .env верны?
3. База данных создана?

```powershell
# Проверка подключения
psql -U postgres -h localhost
```

### Ошибка при миграциях

```powershell
# Удалите старые миграции
python manage.py migrate core zero
python manage.py migrate
```

### Порт 8000 уже занят

```powershell
# Используйте другой порт
python manage.py runserver 8001
```

---

## 📊 Первый запуск

После успешного запуска:

1. Откройте http://localhost:8000/admin
2. Войдите с admin/admin12345
3. Создайте дополнительных преподавателей и студентов
4. Назначьте дисциплины преподавателям
5. Добавьте студентов в группы
6. Начните выставлять оценки!

---

## 🧪 Проверка установки

```powershell
# Проверьте все компоненты
python manage.py check

# Должно вывести:
# System check identified no issues (0 silenced).
```

---

## 📚 Полезные команды

```powershell
# Создать суперпользователя
python manage.py createsuperuser

# Создать обычного пользователя
python manage.py shell
# >>> from django.contrib.auth import get_user_model
# >>> User = get_user_model()
# >>> User.objects.create_user('username', 'email@example.com', 'password', role='student')

# Удалить базу данных и начать заново
python manage.py migrate core zero
python manage.py migrate

# Запустить тесты
python manage.py test

# Собрать статические файлы (для production)
python manage.py collectstatic
```

---

## 🎓 Это важно!

Убедитесь, что виртуальное окружение **всегда активировано** перед работой:

```powershell
# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

---

## 📞 Если что-то не работает

1. Проверьте версии:
   ```powershell
   python --version  # Должно быть 3.11+
   pip --version
   ```

2. Переустановите зависимости:
   ```powershell
   pip install --upgrade -r requirements.txt
   ```

3. Очистите кэш:
   ```powershell
   # Windows
   for /d %G in (__pycache__) do rmdir /s /q "%G"
   
   # Linux
   find . -type d -name __pycache__ -exec rm -rf {} +
   ```

**Успехов в разработке! 🚀**
