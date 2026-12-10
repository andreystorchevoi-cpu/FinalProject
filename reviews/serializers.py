
from rest_framework import serializers
from .models import Review
from bookings.models import Booking


class ReviewSerializer(serializers.ModelSerializer):

    tenant = serializers.ReadOnlyField(
        source='tenant.username'
    )

    property = serializers.ReadOnlyField(
        source='listing_id'
    )

    property_title = serializers.ReadOnlyField(
        source='listing.title'
    )

    class Meta:
        model = Review
        fields = [
            'id',
            'booking',
            'property',
            'property_title',
            'tenant',
            'rating',
            'comment',
            'created_at'
        ]
        read_only_fields = [
            'tenant',
            'property',
            'property_title',
            'created_at'
        ]

    def validate_booking(self, value):
        request = self.context.get('request')

        if value.tenant != request.user:
            raise serializers.ValidationError(
                'You can only review your own booking.'
            )

        if value.status != Booking.Status.COMPLETED:
            raise serializers.ValidationError(
                'You can only review a completed booking.'
            )

        return value

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError(
                'Rating must be between 1 and 5.'
            )

        return value
