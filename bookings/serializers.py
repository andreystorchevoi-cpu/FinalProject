
from datetime import timedelta

from rest_framework import serializers
from django.utils import timezone

from .models import Booking
from properties.models import Property


class BookingSerializer(serializers.ModelSerializer):

    property = serializers.PrimaryKeyRelatedField(
        queryset=Property.objects.all(),
        source='listing'
    )

    tenant = serializers.ReadOnlyField(
        source='tenant.username'
    )

    property_title = serializers.ReadOnlyField(
        source='listing.title'
    )

    class Meta:
        model = Booking
        fields = [
            'id',
            'property',
            'property_title',
            'tenant',
            'start_date',
            'end_date',
            'status',
            'created_at',
            'updated_at'
        ]

        read_only_fields = [
            'tenant',
            'status',
            'created_at',
            'updated_at'
        ]

    def validate_property(self, value):

        request = self.context.get('request')

        if value.status != Property.Status.ACTIVE:
            raise serializers.ValidationError(
                'You cannot book an inactive property.'
            )

        if request and request.user.is_authenticated:
            if value.owner_id == request.user.id:
                raise serializers.ValidationError(
                    'You cannot book your own property.'
                )

        return value

    def validate(self, data):
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        property = data.get('listing')

        today = timezone.localdate()
        max_date = today + timedelta(days=730)

        if start_date < today:
            raise serializers.ValidationError(
                'Start date cannot be in the past.'
            )

        if start_date > max_date or end_date > max_date:
            raise serializers.ValidationError(
                'Booking dates cannot be more than 730 days in the future.'
            )

        if end_date <= start_date:
            raise serializers.ValidationError(
                'End date must be after start date.'
            )

        overlapping_bookings = Booking.objects.filter(
            listing=property,
            status='confirmed',
            start_date__lt=end_date,
            end_date__gt=start_date
        )

        if overlapping_bookings.exists():
            raise serializers.ValidationError(
                'These dates are already booked.'
            )

        return data
