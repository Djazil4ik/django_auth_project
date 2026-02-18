# 📚 Swagger/OpenAPI Документация

## 🚀 Быстрый старт

После запуска сервера документация автоматически доступна по следующим адресам:

- **Swagger UI**: http://localhost:8000/api/schema/swagger-ui/
- **ReDoc**: http://localhost:8000/api/schema/redoc/
- **OpenAPI Schema (JSON)**: http://localhost:8000/api/schema/

## 📖 Что такое drf-spectacular?

`drf-spectacular` - это современная библиотека для генерации OpenAPI 3.0 документации в Django REST Framework. Она автоматически создаёт интерактивную документацию на основе твоих views, serializers и моделей.

### Преимущества перед drf-yasg:
- ✅ Поддержка OpenAPI 3.0 (более новый стандарт)
- ✅ Автоматическая генерация схем
- ✅ Лучшая поддержка типизации
- ✅ Активная разработка и обновления
- ✅ Встроенная поддержка JWT

## 🔧 Установка (уже настроено в проекте)

```bash
pip install drf-spectacular
```

### Настройки в settings.py:

```python
INSTALLED_APPS = [
    # ...
    'drf_spectacular',
]

REST_FRAMEWORK = {
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

SPECTACULAR_SETTINGS = {
    'TITLE': 'Django JWT Auth API',
    'DESCRIPTION': 'API документация для Django приложения с JWT аутентификацией',
    'VERSION': '1.0.0',
    
    # JWT Security
    'COMPONENTS': {
        'securitySchemes': {
            'bearerAuth': {
                'type': 'http',
                'scheme': 'bearer',
                'bearerFormat': 'JWT',
            }
        }
    },
}
```

## 🎯 Использование Swagger UI

### 1. Открой Swagger UI
Перейди на http://localhost:8000/api/schema/swagger-ui/

### 2. Авторизация через JWT

#### Шаг 1: Войди в систему
1. Найди endpoint `POST /api/auth/login/`
2. Нажми "Try it out"
3. Введи данные:
```json
{
  "email": "test@example.com",
  "password": "SecurePass123!"
}
```
4. Нажми "Execute"
5. Скопируй значение `access` из ответа

#### Шаг 2: Авторизуйся в Swagger
1. Нажми кнопку **"Authorize"** (🔓) в правом верхнем углу
2. В поле "Value" введи: `Bearer <твой_access_token>`
   - Пример: `Bearer eyJ0eXAiOiJKV1QiLCJhbGc...`
3. Нажми "Authorize"
4. Теперь все запросы будут автоматически включать JWT токен!

#### Шаг 3: Тестируй защищённые endpoints
Теперь можешь тестировать защищённые endpoints, например:
- `GET /api/auth/profile/`

### 3. Тестирование endpoints

Каждый endpoint можно протестировать прямо в браузере:

#### Регистрация нового пользователя
```
POST /api/auth/register/
```
```json
{
  "name": "Swagger User",
  "email": "swagger@example.com",
  "password": "SecurePass123!",
  "password2": "SecurePass123!"
}
```

#### Вход
```
POST /api/auth/login/
```
```json
{
  "email": "swagger@example.com",
  "password": "SecurePass123!"
}
```

#### Обновление токена
```
POST /api/auth/refresh/
```
(Refresh token автоматически отправляется из cookie)

#### Профиль (требует авторизации)
```
GET /api/auth/profile/
```

#### Выход (требует авторизации)
```
POST /api/auth/logout/
```

## 📝 Документирование своих endpoints

### Базовый пример

```python
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample

@extend_schema(
    summary="Краткое описание",
    description="Подробное описание endpoint",
    request=YourSerializer,
    responses={
        200: OpenApiResponse(
            response=YourSerializer,
            description="Успешный ответ"
        ),
        400: OpenApiResponse(description="Ошибка валидации"),
    },
    tags=['YourTag'],
)
class YourView(APIView):
    def post(self, request):
        # ...
```

### Пример с примерами ответов

```python
@extend_schema(
    summary="Создание поста",
    request=PostSerializer,
    responses={
        201: OpenApiResponse(
            response=PostSerializer,
            description="Пост создан",
            examples=[
                OpenApiExample(
                    'Success Example',
                    value={
                        'id': 1,
                        'title': 'Мой первый пост',
                        'content': 'Содержимое поста',
                        'created_at': '2024-02-18T12:00:00Z'
                    }
                )
            ]
        ),
    },
    tags=['Posts'],
)
class CreatePostView(generics.CreateAPIView):
    # ...
```

### Пример с параметрами запроса

```python
from drf_spectacular.utils import OpenApiParameter
from drf_spectacular.types import OpenApiTypes

@extend_schema(
    summary="Список постов",
    parameters=[
        OpenApiParameter(
            name='page',
            type=OpenApiTypes.INT,
            location=OpenApiParameter.QUERY,
            description='Номер страницы'
        ),
        OpenApiParameter(
            name='search',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Поиск по названию'
        ),
    ],
    responses={200: PostSerializer(many=True)},
    tags=['Posts'],
)
class PostListView(generics.ListAPIView):
    # ...
```

## 🎨 Swagger UI функции

### 1. Фильтрация endpoints
Используй поиск в верхней части страницы для фильтрации endpoints по названию или тегу.

### 2. Схемы (Schemas)
Внизу страницы находятся все схемы данных (serializers), которые показывают структуру объектов.

### 3. Авторизация
- **Bearer Token**: Для JWT токенов
- **Cookie Auth**: Для refresh token (автоматически)

### 4. Примеры запросов
Каждый endpoint показывает:
- Тип запроса (GET, POST, PUT, DELETE)
- Параметры
- Тело запроса (Request Body)
- Возможные ответы (Responses)
- Примеры использования

### 5. Try it out
Кнопка "Try it out" позволяет выполнить реальный запрос к API прямо из браузера.

## 📊 ReDoc vs Swagger UI

### Swagger UI (интерактивный)
- ✅ Можно тестировать API
- ✅ Интерактивная форма
- ✅ Авторизация прямо в интерфейсе
- 🔗 http://localhost:8000/api/schema/swagger-ui/

### ReDoc (только для чтения)
- ✅ Красивый дизайн
- ✅ Лучше для документации
- ✅ Трёхколоночный макет
- ❌ Нельзя тестировать
- 🔗 http://localhost:8000/api/schema/redoc/

## 🔐 Безопасность в Swagger

### 1. Production режим

В продакшене можно скрыть Swagger:

```python
# settings.py
if not DEBUG:
    # Отключить Swagger в продакшене
    SPECTACULAR_SETTINGS['SERVE_INCLUDE_SCHEMA'] = False
```

Или добавить авторизацию:

```python
# urls.py
from django.contrib.auth.decorators import login_required

urlpatterns = [
    path('api/schema/swagger-ui/', 
         login_required(SpectacularSwaggerView.as_view(url_name='schema')), 
         name='swagger-ui'),
]
```

### 2. Настройка CORS для Swagger

Убедись что Swagger UI может делать запросы к API:

```python
# settings.py
CORS_ALLOWED_ORIGINS = [
    "http://localhost:8000",  # Для Swagger UI
    "http://localhost:3000",  # Для фронтенда
]
```

## 🎯 Полезные команды

### Генерация OpenAPI схемы в файл

```bash
python manage.py spectacular --color --file schema.yml
```

Это создаст `schema.yml` файл с полной OpenAPI спецификацией.

### Валидация схемы

```bash
python manage.py spectacular --validate
```

## 📚 Дополнительные настройки

### Кастомизация UI

```python
SPECTACULAR_SETTINGS = {
    # ...
    'SWAGGER_UI_SETTINGS': {
        'deepLinking': True,
        'persistAuthorization': True,  # Сохранять токен между обновлениями
        'displayOperationId': True,
        'filter': True,  # Включить поиск
        'syntaxHighlight.theme': 'monokai',  # Тема подсветки кода
    },
}
```

### Группировка endpoints по тегам

```python
@extend_schema(tags=['Authentication'])
class LoginView(APIView):
    # ...

@extend_schema(tags=['Posts'])
class PostListView(generics.ListAPIView):
    # ...
```

### Кастомные описания для моделей

```python
# serializers.py
from drf_spectacular.utils import extend_schema_serializer, OpenApiExample

@extend_schema_serializer(
    examples=[
        OpenApiExample(
            'User Example',
            value={
                'id': 1,
                'name': 'Иван Иванов',
                'email': 'ivan@example.com',
            }
        )
    ]
)
class UserSerializer(serializers.ModelSerializer):
    # ...
```

## 🚀 Tips & Tricks

### 1. Автоматическое сохранение токена
Swagger UI автоматически сохраняет JWT токен если включена опция `persistAuthorization: True`.

### 2. Тестирование с curl
Можно скопировать curl команду из Swagger UI после выполнения запроса (кнопка "Copy as cURL").

### 3. Экспорт в Postman
Можно импортировать OpenAPI схему в Postman:
1. Открой http://localhost:8000/api/schema/
2. Скопируй JSON
3. В Postman: Import → Raw text → Paste

### 4. Mock сервер
Используй схему для создания mock сервера в Postman или других инструментах.

## 🔍 Troubleshooting

### Swagger UI не открывается
```bash
# Проверь что установлено
pip list | grep drf-spectacular

# Проверь что добавлено в INSTALLED_APPS
python manage.py shell -c "from django.conf import settings; print('drf_spectacular' in settings.INSTALLED_APPS)"
```

### Endpoints не отображаются
- Убедись что views используют DRF классы (APIView, generics.*)
- Проверь что `DEFAULT_SCHEMA_CLASS` настроен правильно

### JWT не работает в Swagger
- Проверь формат: должно быть `Bearer <token>`, не просто `<token>`
- Убедись что токен валидный (не истёк)

## 📖 Полезные ссылки

- [drf-spectacular документация](https://drf-spectacular.readthedocs.io/)
- [OpenAPI Specification](https://swagger.io/specification/)
- [Swagger UI документация](https://swagger.io/docs/open-source-tools/swagger-ui/)

---

🎉 **Swagger готов к использованию!** Открывай http://localhost:8000/api/schema/swagger-ui/ и тестируй API!