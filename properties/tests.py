
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from .models import Property, PropertyView
from accounts.models import Profile


User = get_user_model()


class PropertyAPITestCase(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.user = User.objects.create_user(
            username='test_landlord',
            email='landlord_test@example.com',
            password='testpassword123'
        )

        profile = Profile.get_for_user(self.user)
        profile.role = Profile.Role.LANDLORD
        profile.save()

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
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(
            response.data['results'][0]['title'],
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
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(
            response.data['results'][0]['city'],
            'Berlin'
        )

    def test_authenticated_user_view_history(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(
            f'/api/properties/{self.property.id}/'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            PropertyView.objects.filter(
                user=self.user,
                property=self.property
            ).count(),
            1
        )

    def test_anonymous_user_not_saved_in_history(self):
        response = self.client.get(
            f'/api/properties/{self.property.id}/'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(PropertyView.objects.count(), 0)

    def test_tenant_cannot_create_property(self):
        tenant = User.objects.create_user(
            username='test_tenant',
            email='tenant_test@example.com',
            password='testpassword123'
        )

        self.client.force_authenticate(user=tenant)

        data = {
            'title': 'Tenant Property',
            'description': 'This should not be created.',
            'price': '1500.00',
            'city': 'Berlin',
            'district': 'Mitte',
            'rooms': 2,
            'property_type': 'apartment',
            'status': 'active'
        }

        response = self.client.post(
            '/api/properties/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, 403)

    def test_inactive_property_not_in_public_list(self):
        self.property.status = Property.Status.INACTIVE
        self.property.save()

        response = self.client.get('/api/properties/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 0)




