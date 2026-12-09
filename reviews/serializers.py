from rest_framework import serializers
from .models import Review
from properties.models import Property


class ReviewSerializer(serializers.ModelSerializer):

    tenant = serializers.ReadOnlyField(
        source='tenant.username'
    )
    property = serializers.PrimaryKeyRelatedField(
        queryset=Property.objects.all(),
        source='listing'
    )
    property_title = serializers.ReadOnlyField(
        source='listing.title'
    )

    class Meta:
        model = Review
        fields = [
            'id',
            'property',
            'property_title',
            'tenant',
            'rating',
            'comment',
            'created_at'
        ]
        read_only_fields = [
            'tenant',
            'created_at'
        ]

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError(
                'Rating must be between 1 and 5.'
            )

        return value