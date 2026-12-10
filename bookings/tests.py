
from datetime import timedelta

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone

from rest_framework.test import APIClient

from properties.models import Property
from accounts.models import Profile
from .models import Booking


User = get_user_model()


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

        landlord_profile = Profile.get_for_user(self.landlord)
        landlord_profile.role = Profile.Role.LANDLORD
        landlord_profile.save()

        self.start_date = timezone.localdate() + timedelta(days=1)
        self.end_date = self.start_date + timedelta(days=5)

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
            'start_date': self.start_date,
            'end_date': self.end_date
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
            start_date=self.start_date,
            end_date=self.end_date
        )

        self.client.force_authenticate(user=self.tenant)

        response = self.client.get('/api/bookings/')

        self.assertEqual(response.data['count'], 1)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(
            response.data['results'][0]['status'],
            'pending'
        )

    def test_cannot_book_own_property(self):
        self.client.force_authenticate(user=self.landlord)

        data = {
            'property': self.property.id,
            'start_date': self.start_date,
            'end_date': self.end_date
        }

        response = self.client.post(
            '/api/bookings/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('own property', str(response.data))

    def test_cannot_book_inactive_property(self):
        self.property.status = Property.Status.INACTIVE
        self.property.save()

        self.client.force_authenticate(user=self.tenant)

        data = {
            'property': self.property.id,
            'start_date': self.start_date,
            'end_date': self.end_date
        }

        response = self.client.post(
            '/api/bookings/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('inactive property', str(response.data))

    def test_landlord_cannot_create_booking(self):
        another_landlord = User.objects.create_user(
            username='another_landlord',
            email='another_landlord@example.com',
            password='testpassword123'
        )

        another_property = Property.objects.create(
            owner=another_landlord,
            title='Another Test House',
            description='Another house in Berlin.',
            price=1500,
            city='Berlin',
            district='Mitte',
            rooms=2,
            property_type='house'
        )

        self.client.force_authenticate(user=self.landlord)

        data = {
            'property': another_property.id,
            'start_date': self.start_date,
            'end_date': self.end_date
        }

        response = self.client.post(
            '/api/bookings/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, 403)
        self.assertIn(
            'Only tenants can create bookings.',
            str(response.data)
        )

    def test_cannot_create_overlapping_booking(self):
        Booking.objects.create(
            listing=self.property,
            tenant=self.tenant,
            start_date=self.start_date,
            end_date=self.end_date,
            status='confirmed'
        )

        self.client.force_authenticate(user=self.tenant)

        data = {
            'property': self.property.id,
            'start_date': str(self.start_date),
            'end_date': str(self.end_date + timedelta(days=3))
        }

        response = self.client.post(
            '/api/bookings/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('already booked', str(response.data))

    def test_cannot_confirm_overlapping_booking(self):
        Booking.objects.create(
            listing=self.property,
            tenant=self.tenant,
            start_date=self.start_date,
            end_date=self.end_date,
            status='confirmed'
        )

        second_tenant = User.objects.create_user(
            username='second_tenant',
            email='second@example.com',
            password='testpassword123'
        )

        second_booking = Booking.objects.create(
            listing=self.property,
            tenant=second_tenant,
            start_date=self.start_date + timedelta(days=1),
            end_date=self.end_date + timedelta(days=4),
            status='pending'
        )

        self.client.force_authenticate(user=self.landlord)

        response = self.client.patch(
            f'/api/bookings/{second_booking.id}/status/',
            {'status': 'confirmed'},
            format='json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('already booked', str(response.data))

    def test_cannot_create_booking_in_the_past(self):
        self.client.force_authenticate(user=self.tenant)

        past_start = timezone.localdate() - timedelta(days=1)
        future_end = timezone.localdate() + timedelta(days=1)

        data = {
            'property': self.property.id,
            'start_date': str(past_start),
            'end_date': str(future_end)
        }

        response = self.client.post(
            '/api/bookings/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('past', str(response.data))

    def test_cannot_create_booking_starting_100_years_ahead(self):
        self.client.force_authenticate(user=self.tenant)

        far_future_start = timezone.localdate() + timedelta(days=36500)
        far_future_end = far_future_start + timedelta(days=5)

        data = {
            'property': self.property.id,
            'start_date': str(far_future_start),
            'end_date': str(far_future_end)
        }

        response = self.client.post(
            '/api/bookings/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('730 days', str(response.data))

    def test_cannot_create_booking_ending_100_years_ahead(self):
        self.client.force_authenticate(user=self.tenant)

        normal_start = timezone.localdate() + timedelta(days=1)
        far_future_end = timezone.localdate() + timedelta(days=36500)

        data = {
            'property': self.property.id,
            'start_date': str(normal_start),
            'end_date': str(far_future_end)
        }

        response = self.client.post(
            '/api/bookings/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('730 days', str(response.data))
