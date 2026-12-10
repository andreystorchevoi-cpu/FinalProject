
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()


class EmailLoginTestCase(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.user = User.objects.create_user(
            username='different_username',
            email='landlord_test@example.com',
            password='testpassword123'
        )

    def test_login_with_email_when_username_is_different(self):
        response = self.client.post(
            '/api/accounts/login/',
            {
                'email': 'landlord_test@example.com',
                'password': 'testpassword123'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_login_with_wrong_password(self):
        response = self.client.post(
            '/api/accounts/login/',
            {
                'email': 'landlord_test@example.com',
                'password': 'wrongpassword'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 401)

