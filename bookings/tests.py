
from django.test import TestCase
from django.contrib.auth import get_user_model
User = get_user_model()
from rest_framework.test import APIClient

from properties.models import Property
from .models import Booking


class BookingAPITestCase(TestCase):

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
            title='Test House',
            description='House in Munich.',
            price=2000,
            city='Munich',
            district='Schwabing',
            rooms=3,
            property_type='house'
        )

    def test_create_booking(self):
        self.client.force_authenticate(user=self.tenant)

        data = {
            'property': self.property.id,
            'start_date': '2026-12-10',
            'end_date': '2026-12-15'
        }

        response = self.client.post(
            '/api/bookings/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.data['status'],
            'pending'
        )

    def test_booking_list(self):
        Booking.objects.create(
            listing=self.property,
            tenant=self.tenant,
            start_date='2026-12-10',
            end_date='2026-12-15'
        )

        self.client.force_authenticate(user=self.tenant)

        response = self.client.get('/api/bookings/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['status'],
            'pending'
        )
