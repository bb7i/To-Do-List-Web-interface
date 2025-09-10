from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model


class RegistrationTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_register(self):
        res = self.client.post(reverse('users-register'), {
            'email': 'test@example.com',
            'password': 'SuperSecret123',
            'first_name': 'Test',
            'last_name': 'User',
        }, format='json')
        self.assertEqual(res.status_code, 201)
        self.assertTrue(get_user_model().objects.filter(email='test@example.com').exists())

    def test_password_reset_flow(self):
        # Create user
        self.client.post(reverse('users-register'), {
            'email': 'reset@example.com', 'password': 'StrongPass123'
        }, format='json')
        # Request reset (email printed to console backend)
        res = self.client.post(reverse('password-reset-request'), {'email': 'reset@example.com'}, format='json')
        self.assertEqual(res.status_code, 200)

# Create your tests here.
