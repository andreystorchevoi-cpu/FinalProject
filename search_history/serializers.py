from rest_framework import serializers
from .models import SearchQuery


class SearchQuerySerializer(serializers.ModelSerializer):

    user = serializers.ReadOnlyField(
        source='user.username'
    )

    class Meta:
        model = SearchQuery
        fields = '__all__'
        read_only_fields = ['user', 'created_at']