from rest_framework import serializers
from .models import Booking
from properties.models import Property
from django.utils import timezone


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