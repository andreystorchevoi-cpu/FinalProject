from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()
from rest_framework.test import APIClient

from .models import Property


class PropertyAPITestCase(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.user = User.objects.create_user(
            username='test_landlord',
            password='testpassword123'
        )

        self.property = Property.objects.create(
            owner=self.user,
            title='Test Apartment',
            description='Beautiful apartment in Berlin.',
            price=1000,
            city='Berlin',
            district='Mitte',
            rooms=2,
            property_type='apartment'
        )

    def test_property_list(self):
        response = self.client.get('/api/properties/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['title'],
            'Test Apartment'
        )

    def test_create_property(self):
        self.client.force_authenticate(user=self.user)

        data = {
            'title': 'New Test House',
            'description': 'A new house in Munich.',
            'price': '2000.00',
            'city': 'Munich',
            'district': 'Schwabing',
            'rooms': 3,
            'property_type': 'house',
            'status': 'active'
        }

        response = self.client.post(
            '/api/properties/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.data['title'],
            'New Test House'
        )

    def test_property_detail(self):
        response = self.client.get(
            f'/api/properties/{self.property.id}/'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data['title'],
            'Test Apartment'
        )
        self.assertEqual(
            response.data['views_count'],
            1
        )

    def test_filter_by_city(self):
        response = self.client.get(
            '/api/properties/?city=Berlin'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['city'],
            'Berlin'
        )