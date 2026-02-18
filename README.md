# Django JWT Authentication API

Django REST API с JWT аутентификацией, использующий httpOnly cookies для безопасного хранения токенов.

## 🚀 Возможности

- ✅ JWT аутентификация (Access + Refresh tokens)
- ✅ Refresh token в httpOnly cookie
- ✅ CORS настроен для фронтенда
- ✅ Кастомная модель User (id, name, email, password, created_at)
- ✅ Защищённые эндпоинты с Authorization header
- ✅ **Swagger UI / OpenAPI документация** (через drf-spectacular)

## 📦 Установка

### 1. Клонируй проект и установи зависимости

```bash
cd backend
python -m venv venv
source venv/bin/activate  # На Windows: venv\Scripts\activate
pip install -r ../requirements.txt
```

### 2. Примени миграции

```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Создай суперпользователя (опционально)

```bash
python manage.py createsuperuser
```

### 4. Запусти сервер

```bash
python manage.py runserver
```

Сервер запустится на `http://127.0.0.1:8000/`

## 📚 Swagger / API Документация

После запуска сервера интерактивная документация доступна по адресу:

- **Swagger UI**: http://127.0.0.1:8000/api/schema/swagger-ui/
- **ReDoc**: http://127.0.0.1:8000/api/schema/redoc/
- **OpenAPI Schema**: http://127.0.0.1:8000/api/schema/

### Как использовать Swagger UI:

1. Открой http://127.0.0.1:8000/api/schema/swagger-ui/
2. Войди через endpoint `POST /api/auth/login/`
3. Скопируй `access` token из ответа
4. Нажми кнопку **"Authorize"** (🔓)
5. Введи: `Bearer <твой_токен>`
6. Теперь можешь тестировать все защищённые endpoints!

📖 **Подробная документация**: см. [SWAGGER.md](SWAGGER.md)

## 🔐 API Endpoints

### Публичные эндпоинты (не требуют авторизации)

#### 1. Регистрация
```http
POST /api/auth/register/
Content-Type: application/json

{
  "name": "Иван Иванов",
  "email": "ivan@example.com",
  "password": "SecurePass123!",
  "password2": "SecurePass123!"
}
```

**Ответ (201):**
```json
{
  "user": {
    "id": 1,
    "name": "Иван Иванов",
    "email": "ivan@example.com",
    "created_at": "2024-02-18T12:00:00Z"
  },
  "message": "Пользователь успешно зарегистрирован"
}
```

#### 2. Вход (Login)
```http
POST /api/auth/login/
Content-Type: application/json

{
  "email": "ivan@example.com",
  "password": "SecurePass123!"
}
```

**Ответ (200):**
```json
{
  "user": {
    "id": 1,
    "name": "Иван Иванов",
    "email": "ivan@example.com",
    "created_at": "2024-02-18T12:00:00Z"
  },
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**+ Cookie:**
```
Set-Cookie: refresh_token=eyJ0eXAiOiJKV1QiLCJhbGc...; HttpOnly; SameSite=Lax; Max-Age=604800
```

#### 3. Обновление токена
```http
POST /api/auth/refresh/
Cookie: refresh_token=eyJ0eXAiOiJKV1QiLCJhbGc...
```

**Ответ (200):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Защищённые эндпоинты (требуют Authorization header)

#### 4. Профиль пользователя
```http
GET /api/auth/profile/
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
```

**Ответ (200):**
```json
{
  "id": 1,
  "name": "Иван Иванов",
  "email": "ivan@example.com",
  "created_at": "2024-02-18T12:00:00Z"
}
```

#### 5. Выход (Logout)
```http
POST /api/auth/logout/
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
```

**Ответ (200):**
```json
{
  "message": "Успешный выход"
}
```

## 🔧 Настройки

### CORS
Фронтенд домен настроен в `config/settings.py`:
```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
```

### JWT Токены
```python
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=30),  # Access token живёт 30 минут
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),     # Refresh token живёт 7 дней
}
```

## 🎯 Использование на фронтенде

### Пример с Fetch API

```javascript
// Логин
const login = async (email, password) => {
  const response = await fetch('http://localhost:8000/api/auth/login/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    credentials: 'include', // Важно! Для отправки/получения cookies
    body: JSON.stringify({ email, password }),
  });
  
  const data = await response.json();
  // Сохрани access token в localStorage или state
  localStorage.setItem('accessToken', data.access);
  return data;
};

// Защищённый запрос
const getProfile = async () => {
  const accessToken = localStorage.getItem('accessToken');
  
  const response = await fetch('http://localhost:8000/api/auth/profile/', {
    method: 'GET',
    headers: {
      'Authorization': `Bearer ${accessToken}`,
    },
    credentials: 'include',
  });
  
  return await response.json();
};

// Обновление токена
const refreshToken = async () => {
  const response = await fetch('http://localhost:8000/api/auth/refresh/', {
    method: 'POST',
    credentials: 'include', // Отправит refresh_token cookie
  });
  
  const data = await response.json();
  localStorage.setItem('accessToken', data.access);
  return data;
};
```

### Пример с Axios

```javascript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  withCredentials: true, // Для cookies
});

// Interceptor для автоматического добавления токена
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('accessToken');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Логин
const login = async (email, password) => {
  const response = await api.post('/auth/login/', { email, password });
  localStorage.setItem('accessToken', response.data.access);
  return response.data;
};

// Защищённый запрос
const getProfile = async () => {
  const response = await api.get('/auth/profile/');
  return response.data;
};
```

## 📁 Структура проекта

```
django_auth_project/
├── backend/
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py       # Главные настройки Django
│   │   ├── urls.py           # Главные URL маршруты
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── users/
│   │   ├── __init__.py
│   │   ├── models.py         # Кастомная модель User
│   │   ├── serializers.py    # DRF сериализаторы
│   │   ├── views.py          # API views с JWT логикой
│   │   ├── urls.py           # URL маршруты для auth
│   │   ├── admin.py          # Django admin настройки
│   │   └── apps.py
│   ├── manage.py
│   └── db.sqlite3            # База данных (после миграций)
└── requirements.txt          # Python зависимости
```

## 🔒 Безопасность

1. **Refresh token в httpOnly cookie** - защищает от XSS атак
2. **Access token в localStorage/state** - для API запросов
3. **CORS настроен** - только разрешённые домены
4. **Password validation** - встроенная валидация Django
5. **HTTPS в продакшене** - установи `secure=True` для cookies

## 🐛 Типичные ошибки

### CORS error
Убедись что в `settings.py` добавлен домен фронтенда:
```python
CORS_ALLOWED_ORIGINS = ["http://localhost:3000"]
```

### Токен не работает
Проверь что заголовок Authorization имеет формат:
```
Authorization: Bearer <твой_access_token>
```

### Cookie не устанавливается
Убедись что используешь `credentials: 'include'` в fetch или `withCredentials: true` в axios.

## 📝 Админка Django

Админка доступна по адресу: `http://127.0.0.1:8000/admin/`

Создай суперпользователя:
```bash
python manage.py createsuperuser
```

## 🚢 Деплой в продакшен

Перед деплоем измени:

1. `SECRET_KEY` - сгенерируй новый
2. `DEBUG = False`
3. `ALLOWED_HOSTS = ['yourdomain.com']`
4. В cookies установи `secure=True` (требует HTTPS)
5. Используй PostgreSQL вместо SQLite
6. Добавь продакшен домен в `CORS_ALLOWED_ORIGINS`

## 📚 Дополнительные ресурсы

- **[SWAGGER.md](SWAGGER.md)** - Полная документация по Swagger UI
- **[API_TESTING.md](API_TESTING.md)** - Примеры тестирования через curl, Postman, Python
- **[FRONTEND_INTEGRATION.md](FRONTEND_INTEGRATION.md)** - Интеграция с React, Next.js, React Native
- **[PRODUCTION.md](PRODUCTION.md)** - Гайд по деплою на продакшен
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Simple JWT Documentation](https://django-rest-framework-simplejwt.readthedocs.io/)
- [Django CORS Headers](https://github.com/adamchainz/django-cors-headers)
- [drf-spectacular Documentation](https://drf-spectacular.readthedocs.io/)

---

Готово! 🎉 Твой Django JWT Auth API готов к использованию!