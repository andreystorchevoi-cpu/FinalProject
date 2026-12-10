
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend

from .models import Property, PropertyView
from .serializers import PropertySerializer
from search_history.models import SearchQuery
from rest_framework.response import Response


class PropertyListCreateView(generics.ListCreateAPIView):

    queryset = Property.objects.all()
    serializer_class = PropertySerializer

    search_fields = ['title', 'description']

    filter_backends = [
        SearchFilter,
        DjangoFilterBackend,
        OrderingFilter
    ]

    filterset_fields = {
        'city': ['exact', 'icontains'],
        'district': ['exact', 'icontains'],
        'property_type': ['exact'],
        'rooms': ['exact', 'gte', 'lte'],
        'price': ['gte', 'lte'],
    }

    ordering_fields = ['price', 'created_at']
    ordering = ['-created_at']

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated()]

        return [AllowAny()]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def filter_queryset(self, queryset):
        queryset = super().filter_queryset(queryset)

        search_query = self.request.query_params.get('search')

        if search_query and self.request.user.is_authenticated:
            SearchQuery.objects.create(
                user=self.request.user,
                query=search_query
            )

        return queryset


class PropertyDetailView(generics.RetrieveUpdateDestroyAPIView):

    queryset = Property.objects.all()
    serializer_class = PropertySerializer

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()

        instance.views_count += 1
        instance.save(update_fields=['views_count'])

        if request.user.is_authenticated:
            PropertyView.objects.create(
                user=request.user,
                property=instance
            )

        serializer = self.get_serializer(instance)

        return Response(serializer.data)

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]

        return [IsAuthenticated()]

    def get_queryset(self):
        if self.request.method == 'GET':
            return Property.objects.all()

        return Property.objects.filter(owner=self.request.user)

class PopularPropertiesView(generics.ListAPIView):

    queryset = Property.objects.filter(
        status='active'
    ).order_by('-views_count')

    serializer_class = PropertySerializer

    permission_classes = [AllowAny]

