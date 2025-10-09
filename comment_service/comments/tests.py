# comments/tests.py

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Comment

class CommentAPITest(APITestCase):
    """
    Тестирование API-эндпоинтов для CRUD-операций с комментариями.
    """
    
    # Константы для тестовых данных
    TEST_POST_ID = 42
    
    def setUp(self):
        # URL для списка комментариев (POST и GET)
        self.list_url = reverse('comment-list') # Имя маршрута 'comments' из DefaultRouter
        
        # Создание тестового комментария для использования в GET/PUT/DELETE
        self.comment1 = Comment.objects.create(
            post_id=self.TEST_POST_ID,
            author="Тестовый Автор",
            content="Отличный пост!"
        )
        
        # URL для конкретного комментария (GET, PUT, DELETE)
        self.detail_url = reverse('comment-detail', kwargs={'pk': self.comment1.pk})

# ----------------------------------------------------------------------
# 1. Тесты Модели
# ----------------------------------------------------------------------

    def test_comment_creation(self):
        """Проверяет, что объект Comment был создан корректно."""
        self.assertEqual(self.comment1.post_id, self.TEST_POST_ID)
        self.assertEqual(self.comment1.author, "Тестовый Автор")
        self.assertIsNotNone(self.comment1.created_at)

    def test_string_representation(self):
        """Проверяет корректность метода __str__."""
        expected_str = f"Comment by {self.comment1.author} on Post {self.comment1.post_id}"
        self.assertEqual(str(self.comment1), expected_str)

# ----------------------------------------------------------------------
# 2. Тесты API (CRUD)
# ----------------------------------------------------------------------

    def test_can_list_comments(self):
        """Проверка GET-запроса на список комментариев."""
        # Создадим второй комментарий, чтобы убедиться, что список работает
        Comment.objects.create(post_id=1, author="Второй", content="Еще один.")
        response = self.client.get(self.list_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        # Проверяем, что сортировка по умолчанию (order_by('-created_at'))
        self.assertEqual(response.data[0]['author'], "Второй") # Второй создан позже

    def test_can_create_comment(self):
        """Проверка POST-запроса (создание нового комментария)."""
        data = {
            'post_id': 99,
            'author': 'Новый Комментатор',
            'content': 'Я хочу оставить свой след.'
        }
        response = self.client.post(self.list_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comment.objects.count(), 2) # Было 1, стало 2
        self.assertEqual(Comment.objects.get(post_id=99).author, 'Новый Комментатор')

    def test_cannot_create_without_post_id(self):
        """Проверка, что комментарий не будет создан без обязательного поля post_id."""
        invalid_data = {
            'author': 'Плохой Комментатор',
            'content': 'Проверка валидации.'
            # post_id отсутствует
        }
        response = self.client.post(self.list_url, invalid_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('post_id', response.data)
        self.assertEqual(Comment.objects.count(), 1)

    def test_can_retrieve_single_comment(self):
        """Проверка GET-запроса на получение одного комментария по ID."""
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['post_id'], self.TEST_POST_ID)

    def test_can_update_comment(self):
        """Проверка PUT-запроса (полное обновление комментария)."""
        updated_data = {
            'post_id': 42, # Должен быть указан
            'author': 'Обновленный Автор',
            'content': 'Содержание изменено.'
        }
        response = self.client.put(self.detail_url, updated_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.comment1.refresh_from_db()
        self.assertEqual(self.comment1.author, 'Обновленный Автор')

    def test_can_delete_comment(self):
        """Проверка DELETE-запроса."""
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Comment.objects.count(), 0)