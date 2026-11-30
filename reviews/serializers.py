from rest_framework import serializers
from .models import Review


class ReviewSerializer(serializers.ModelSerializer):

    tenant = serializers.ReadOnlyField(
        source='tenant.username'
    )

    property_title = serializers.ReadOnlyField(
        source='property.title'
    )

    class Meta:
        model = Review
        fields = '__all__'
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