import pytest
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Task, Category, UserActivityLog

User = get_user_model()


class TaskModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        self.category = Category.objects.create(
            user=self.user,
            name='Test Category'
        )

    def test_task_creation(self):
        task = Task.objects.create(
            user=self.user,
            title='Test Task',
            description='Test Description',
            priority=Task.Priority.HIGH,
            category=self.category
        )
        self.assertEqual(task.title, 'Test Task')
        self.assertEqual(task.user, self.user)
        self.assertEqual(task.priority, Task.Priority.HIGH)
        self.assertEqual(task.category, self.category)
        self.assertFalse(task.is_completed)

    def test_task_str(self):
        task = Task.objects.create(
            user=self.user,
            title='Test Task'
        )
        self.assertEqual(str(task), 'Test Task')


class CategoryModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )

    def test_category_creation(self):
        category = Category.objects.create(
            user=self.user,
            name='Test Category'
        )
        self.assertEqual(category.name, 'Test Category')
        self.assertEqual(category.user, self.user)

    def test_category_str(self):
        category = Category.objects.create(
            user=self.user,
            name='Test Category'
        )
        self.assertEqual(str(category), 'Test Category')


class UserActivityLogModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )

    def test_activity_log_creation(self):
        log = UserActivityLog.objects.create(
            user=self.user,
            action=UserActivityLog.Action.TASK_CREATED,
            description='Test activity',
            ip_address='127.0.0.1'
        )
        self.assertEqual(log.user, self.user)
        self.assertEqual(log.action, UserActivityLog.Action.TASK_CREATED)
        self.assertEqual(log.description, 'Test activity')
        self.assertEqual(log.ip_address, '127.0.0.1')


class TaskAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        self.category = Category.objects.create(
            user=self.user,
            name='Test Category'
        )
        self.token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token.access_token}')

    def test_create_task(self):
        url = reverse('task-list')
        data = {
            'title': 'New Task',
            'description': 'Task Description',
            'priority': Task.Priority.HIGH,
            'category_id': self.category.id
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 1)
        self.assertEqual(Task.objects.get().title, 'New Task')

    def test_list_tasks(self):
        Task.objects.create(
            user=self.user,
            title='Task 1',
            priority=Task.Priority.MEDIUM
        )
        Task.objects.create(
            user=self.user,
            title='Task 2',
            priority=Task.Priority.HIGH
        )
        
        url = reverse('task-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_toggle_task(self):
        task = Task.objects.create(
            user=self.user,
            title='Test Task',
            is_completed=False
        )
        
        url = reverse('task-toggle', kwargs={'pk': task.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        task.refresh_from_db()
        self.assertTrue(task.is_completed)

    def test_export_csv(self):
        Task.objects.create(
            user=self.user,
            title='Task 1',
            priority=Task.Priority.MEDIUM
        )
        
        url = reverse('task-export-csv')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'text/csv')

    def test_export_pdf(self):
        Task.objects.create(
            user=self.user,
            title='Task 1',
            priority=Task.Priority.MEDIUM
        )
        
        url = reverse('task-export-pdf')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'application/pdf')


class CategoryAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        self.token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token.access_token}')

    def test_create_category(self):
        url = reverse('category-list')
        data = {'name': 'New Category'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Category.objects.count(), 1)
        self.assertEqual(Category.objects.get().name, 'New Category')

    def test_list_categories(self):
        Category.objects.create(user=self.user, name='Category 1')
        Category.objects.create(user=self.user, name='Category 2')
        
        url = reverse('category-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)


class UserAPITest(APITestCase):
    def test_register_user(self):
        url = reverse('users-register')
        data = {
            'email': 'newuser@example.com',
            'password': 'newpass123',
            'first_name': 'John',
            'last_name': 'Doe'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email='newuser@example.com').exists())

    def test_login_user(self):
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        
        url = reverse('token_obtain_pair')
        data = {
            'email': 'test@example.com',
            'password': 'testpass123'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_password_reset_request(self):
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        
        url = reverse('password-reset-request')
        data = {'email': 'test@example.com'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)