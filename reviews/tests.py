
from django.test import TestCase
from django.contrib.auth import get_user_model
User = get_user_model()
from rest_framework.test import APIClient

from properties.models import Property
from bookings.models import Booking
from .models import Review


class ReviewAPITestCase(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.tenant = User.objects.create_user(
            username='test_tenant',
            email='tenant@example.com',
            password='testpassword123'
        )

        self.landlord = User.objects.create_user(
            username='test_landlord',
            email='landlord@example.com',
            password='testpassword123'
        )

        self.property = Property.objects.create(
            owner=self.landlord,
            title='Test Apartment',
            description='Apartment in Berlin.',
            price=1000,
            city='Berlin',
            district='Mitte',
            rooms=2,
            property_type='apartment'
        )

        self.booking = Booking.objects.create(
            listing=self.property,
            tenant=self.tenant,
            start_date='2026-11-10',
            end_date='2026-11-15',
            status='completed'
        )

    def test_create_review(self):
        self.client.force_authenticate(user=self.tenant)

        data = {
            'property': self.property.id,
            'rating': 5,
            'comment': 'Excellent apartment!'
        }

        response = self.client.post(
            '/api/reviews/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['rating'], 5)

    def test_invalid_rating(self):
        self.client.force_authenticate(user=self.tenant)

        data = {
            'property': self.property.id,
            'rating': 6,
            'comment': 'Invalid rating test.'
        }

        response = self.client.post(
            '/api/reviews/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, 400)

