# posts/tests.py

from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Post
from .serializers import PostSerializer

# --------------------------------------------------------------------------
# 1. Тесты для Модели (Post Model Tests)
# --------------------------------------------------------------------------

class PostModelTest(TestCase):
    """
    Тестирование базовой функциональности модели Post.
    """
    @classmethod
    def setUpTestData(cls):
        # Создание объекта Post, который будет использоваться во всех тестах
        cls.post = Post.objects.create(
            title="Тестовый Заголовок",
            content="Содержимое тестового поста.",
            author="Тестовый Автор"
        )

    def test_post_creation(self):
        """Проверяет, что объект Post был создан корректно."""
        self.assertEqual(self.post.title, "Тестовый Заголовок")
        self.assertEqual(self.post.content, "Содержимое тестового поста.")
        self.assertEqual(self.post.author, "Тестовый Автор")
        # Проверяем, что поле created_at заполнилось автоматически
        self.assertIsNotNone(self.post.created_at)

    def test_string_representation(self):
        """Проверяет корректность метода __str__."""
        expected_str = "Тестовый Заголовок"
        self.assertEqual(str(self.post), expected_str)

    def test_max_length(self):
        """Проверяет максимальную длину поля title."""
        max_length = self.post._meta.get_field('title').max_length
        self.assertEqual(max_length, 200)

# --------------------------------------------------------------------------
# 2. Тесты для API (PostViewSet via DRF APITestCase)
# --------------------------------------------------------------------------

class PostAPITest(APITestCase):
    """
    Тестирование API-эндпоинтов для CRUD-операций с постами.
    """
    def setUp(self):
        # URL для списка постов (POST и GET)
        self.list_url = reverse('post-list') # Имя маршрута 'posts' из DefaultRouter
        
        # Создание тестового поста для использования в GET/PUT/DELETE
        self.post1 = Post.objects.create(
            title="Существующий пост",
            content="Проверка функционала",
            author="Джон Доу"
        )
        # URL для конкретного поста (GET, PUT, DELETE)
        self.detail_url = reverse('post-detail', kwargs={'pk': self.post1.pk})

    def test_can_list_posts(self):
        """Проверка GET-запроса на список постов."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Проверяем, что наш созданный пост есть в списке
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], "Существующий пост")

    def test_can_create_post(self):
        """Проверка POST-запроса (создание нового поста)."""
        data = {
            'title': 'Новый пост',
            'content': 'Контент нового поста.',
            'author': 'Тестовый Клиент'
        }
        response = self.client.post(self.list_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Post.objects.count(), 2) # Было 1, стало 2
        self.assertEqual(Post.objects.get(title='Новый пост').author, 'Тестовый Клиент')

    def test_cannot_create_invalid_post(self):
        """Проверка, что пост не будет создан без обязательного поля (title)."""
        data = {
            'content': 'Контент без заголовка.',
            'author': 'Аноним'
        }
        response = self.client.post(self.list_url, data, format='json')
        # Ожидаем ошибку валидации
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        # Проверяем, что количество постов не изменилось
        self.assertEqual(Post.objects.count(), 1)

    def test_can_retrieve_single_post(self):
        """Проверка GET-запроса на получение одного поста по ID."""
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Существующий пост')
        self.assertEqual(response.data['author'], 'Джон Доу')

    def test_can_update_post(self):
        """Проверка PUT-запроса (полное обновление поста)."""
        updated_data = {
            'title': 'Обновленный Заголовок',
            'content': 'Обновленный Контент',
            'author': 'Джейн Доу'
        }
        response = self.client.put(self.detail_url, updated_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.post1.refresh_from_db()
        self.assertEqual(self.post1.title, 'Обновленный Заголовок')
        self.assertEqual(self.post1.author, 'Джейн Доу')

    def test_can_delete_post(self):
        """Проверка DELETE-запроса."""
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        # Проверяем, что пост удален из базы данных
        self.assertEqual(Post.objects.count(), 0)