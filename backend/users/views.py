from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate, get_user_model
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse, OpenApiExample
from drf_spectacular.types import OpenApiTypes
from .serializers import RegisterSerializer, LoginSerializer, UserSerializer

User = get_user_model()


@extend_schema(
    summary="Регистрация нового пользователя",
    description="Создание нового пользователя с указанием имени, email и пароля",
    request=RegisterSerializer,
    responses={
        201: OpenApiResponse(
            response=UserSerializer,
            description="Пользователь успешно зарегистрирован",
            examples=[
                OpenApiExample(
                    'Success',
                    value={
                        'user': {
                            'id': 1,
                            'name': 'Иван Иванов',
                            'email': 'ivan@example.com',
                            'created_at': '2024-02-18T12:00:00Z'
                        },
                        'message': 'Пользователь успешно зарегистрирован'
                    }
                )
            ]
        ),
        400: OpenApiResponse(description="Ошибка валидации данных"),
    },
    tags=['Authentication'],
)
class RegisterView(generics.CreateAPIView):
    """
    API endpoint для регистрации нового пользователя
    POST /api/auth/register/
    Body: { "name": "...", "email": "...", "password": "...", "password2": "..." }
    """
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = RegisterSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        return Response({
            'user': UserSerializer(user).data,
            'message': 'Пользователь успешно зарегистрирован'
        }, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Вход пользователя",
    description="Аутентификация пользователя. Возвращает access token в теле ответа и refresh token в httpOnly cookie",
    request=LoginSerializer,
    responses={
        200: OpenApiResponse(
            description="Успешная авторизация",
            examples=[
                OpenApiExample(
                    'Success',
                    value={
                        'user': {
                            'id': 1,
                            'name': 'Иван Иванов',
                            'email': 'ivan@example.com',
                            'created_at': '2024-02-18T12:00:00Z'
                        },
                        'access': 'eyJ0eXAiOiJKV1QiLCJhbGc...'
                    }
                )
            ]
        ),
        401: OpenApiResponse(
            description="Неверный email или пароль",
            examples=[
                OpenApiExample(
                    'Error',
                    value={'error': 'Неверный email или пароль'}
                )
            ]
        ),
    },
    tags=['Authentication'],
)
class LoginView(APIView):
    """
    API endpoint для входа пользователя
    POST /api/auth/login/
    Body: { "email": "...", "password": "..." }
    Возвращает access token в теле ответа и refresh token в httpOnly cookie
    """
    permission_classes = (AllowAny,)
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        password = serializer.validated_data['password']
        
        user = authenticate(email=email, password=password)
        
        if user is None:
            return Response({
                'error': 'Неверный email или пароль'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        # Генерация JWT токенов
        refresh = RefreshToken.for_user(user)
        
        response = Response({
            'user': UserSerializer(user).data,
            'access': str(refresh.access_token),
        }, status=status.HTTP_200_OK)
        
        # Установка refresh token в httpOnly cookie
        response.set_cookie(
            key='refresh_token',
            value=str(refresh),
            httponly=True,
            secure=False,  # В продакшене должно быть True (HTTPS)
            samesite='Lax',
            max_age=60 * 60 * 24 * 7  # 7 дней
        )
        
        return response


@extend_schema(
    summary="Выход пользователя",
    description="Выход из системы. Удаляет refresh token из httpOnly cookie",
    request=None,
    responses={
        200: OpenApiResponse(
            description="Успешный выход",
            examples=[
                OpenApiExample(
                    'Success',
                    value={'message': 'Успешный выход'}
                )
            ]
        ),
        401: OpenApiResponse(description="Не авторизован"),
    },
    tags=['Authentication'],
)
class LogoutView(APIView):
    """
    API endpoint для выхода пользователя
    POST /api/auth/logout/
    Удаляет refresh token из cookie
    """
    permission_classes = (IsAuthenticated,)
    
    def post(self, request):
        response = Response({
            'message': 'Успешный выход'
        }, status=status.HTTP_200_OK)
        
        # Удаление refresh token cookie
        response.delete_cookie('refresh_token')
        
        return response


@extend_schema(
    summary="Обновление access token",
    description="Получение нового access token используя refresh token из httpOnly cookie",
    request=None,
    responses={
        200: OpenApiResponse(
            description="Токен успешно обновлён",
            examples=[
                OpenApiExample(
                    'Success',
                    value={'access': 'eyJ0eXAiOiJKV1QiLCJhbGc...'}
                )
            ]
        ),
        401: OpenApiResponse(
            description="Refresh token не найден или невалиден",
            examples=[
                OpenApiExample(
                    'Error',
                    value={'error': 'Refresh token не найден'}
                )
            ]
        ),
    },
    tags=['Authentication'],
)
class RefreshTokenView(APIView):
    """
    API endpoint для обновления access token
    POST /api/auth/refresh/
    Берёт refresh token из httpOnly cookie и возвращает новый access token
    """
    permission_classes = (AllowAny,)
    
    def post(self, request):
        refresh_token = request.COOKIES.get('refresh_token')
        
        if not refresh_token:
            return Response({
                'error': 'Refresh token не найден'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        try:
            refresh = RefreshToken(refresh_token)
            
            response = Response({
                'access': str(refresh.access_token),
            }, status=status.HTTP_200_OK)
            
            # Обновление refresh token в cookie (rotation)
            response.set_cookie(
                key='refresh_token',
                value=str(refresh),
                httponly=True,
                secure=False,  # В продакшене должно быть True (HTTPS)
                samesite='Lax',
                max_age=60 * 60 * 24 * 7  # 7 дней
            )
            
            return response
            
        except Exception as e:
            return Response({
                'error': 'Невалидный refresh token'
            }, status=status.HTTP_401_UNAUTHORIZED)


@extend_schema(
    summary="Получение профиля текущего пользователя",
    description="Возвращает данные авторизованного пользователя. Требует Authorization: Bearer <access_token>",
    request=None,
    responses={
        200: OpenApiResponse(
            response=UserSerializer,
            description="Профиль пользователя",
            examples=[
                OpenApiExample(
                    'Success',
                    value={
                        'id': 1,
                        'name': 'Иван Иванов',
                        'email': 'ivan@example.com',
                        'created_at': '2024-02-18T12:00:00Z'
                    }
                )
            ]
        ),
        401: OpenApiResponse(description="Не авторизован"),
    },
    tags=['User'],
)
class UserProfileView(APIView):
    """
    API endpoint для получения профиля текущего пользователя
    GET /api/auth/profile/
    Требует Authorization: Bearer <access_token>
    """
    permission_classes = (IsAuthenticated,)
    
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)