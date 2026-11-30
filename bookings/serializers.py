from rest_framework import serializers
from .models import Booking
from django.utils import timezone

class BookingSerializer(serializers.ModelSerializer):

    tenant = serializers.ReadOnlyField(
        source='tenant.username'
    )

    property_title = serializers.ReadOnlyField(
        source='property.title'
    )

    class Meta:
        model = Booking
        fields = '__all__'
        read_only_fields = [
            'tenant',
            'status',
            'created_at',
            'updated_at'
        ]

    def validate(self, data):

        start_date = data.get('start_date')
        end_date = data.get('end_date')

        if start_date < timezone.localdate():
            raise serializers.ValidationError(
                'Start date cannot be in the past.'
            )

        if end_date <= start_date:
            raise serializers.ValidationError(
                'End date must be after start date.'
            )

        return data