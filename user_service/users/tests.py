# users/tests.py

from django.urls import reverse
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

class UserAuthTest(APITestCase):
    """
    Тестирование API для регистрации, входа (токена) и управления пользователями.
    """
    
    def setUp(self):
        # Создание тестового пользователя для использования в логине/API
        self.username = 'testuser'
        self.email = 'test@example.com'
        self.password = 'StrongPass123'
        self.user = User.objects.create_user(
            username=self.username,
            email=self.email,
            password=self.password
        )
        
        # URL-адреса, определённые в urls.py
        self.register_url = reverse('auth_register')
        self.token_url = reverse('token_obtain_pair')
        self.user_list_url = reverse('user-list') # Маршрут из DefaultRouter для UserViewSet

# ----------------------------------------------------------------------
# 1. Тесты Регистрации (RegisterView)
# ----------------------------------------------------------------------
        
    def test_registration_success(self):
        """Проверяет успешную регистрацию нового пользователя."""
        new_data = {
            'username': 'newuser',
            'email': 'newuser@mail.com',
            'password': 'NewPassword456'
        }
        response = self.client.post(self.register_url, new_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 2) # Было 1, стало 2
        # Проверяем, что пароль не был возвращён в ответе
        self.assertNotIn('password', response.data)
        
    def test_registration_missing_field(self):
        """Проверяет неудачную регистрацию без обязательного поля (username)."""
        invalid_data = {
            'email': 'bad@mail.com',
            'password': 'BadPass789'
        }
        response = self.client.post(self.register_url, invalid_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('username', response.data)
        self.assertEqual(User.objects.count(), 1)
        
    def test_registration_duplicate_username(self):
        """Проверяет неудачную регистрацию с уже существующим именем пользователя."""
        duplicate_data = {
            'username': self.username, # Используем существующее имя
            'email': 'another@mail.com',
            'password': 'NewPassword456'
        }
        response = self.client.post(self.register_url, duplicate_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('username', response.data)

# ----------------------------------------------------------------------
# 2. Тесты Аутентификации (Токен)
# ----------------------------------------------------------------------

    def test_token_obtain_pair_success(self):
        """Проверяет успешное получение пары токенов (access и refresh)."""
        login_data = {
            'username': self.username,
            'password': self.password
        }
        response = self.client.post(self.token_url, login_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_token_obtain_pair_invalid_credentials(self):
        """Проверяет неудачный вход с неверным паролем."""
        invalid_data = {
            'username': self.username,
            'password': 'WrongPassword' 
        }
        response = self.client.post(self.token_url, invalid_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('detail', response.data)
        
# ----------------------------------------------------------------------
# 3. Тесты UserViewSet (ReadOnly)
# ----------------------------------------------------------------------

    def test_user_list_unauthorized(self):
        """Проверяет, что неавторизованный пользователь не может получить список пользователей."""
        # Поскольку у вас нет явного `permission_classes`, по умолчанию используется
        # IsAuthenticated, но иногда AllowAny, в зависимости от глобальных настроек DRF.
        # Для безопасности проверим, что доступ ограничен.
        response = self.client.get(self.user_list_url)
        # Ожидаем 403 (Forbidden) или 401 (Unauthorized)
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_401_UNAUTHORIZED])


    def test_user_list_authorized(self):
        """Проверяет, что авторизованный пользователь может получить список пользователей."""
        # 1. Получаем токен
        login_data = {'username': self.username, 'password': self.password}
        token_response = self.client.post(self.token_url, login_data, format='json')
        token = token_response.data['access']
        
        # 2. Устанавливаем заголовок авторизации
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        # 3. Делаем запрос
        response = self.client.get(self.user_list_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1) # Только наш тестовый пользователь
        self.assertEqual(response.data[0]['username'], self.username)
        
        # 4. Проверяем, что API является ReadOnly (попытка POST не удастся)
        post_response = self.client.post(self.user_list_url, {'username': 'hacker', 'password': '123'})
        self.assertEqual(post_response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        
        # Очищаем заголовок авторизации после теста
        self.client.credentials()