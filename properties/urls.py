from django.urls import path
from .views import (
    PropertyListCreateView,
    PropertyDetailView,
    PopularPropertiesView
)

urlpatterns = [
    path('', PropertyListCreateView.as_view(), name='property-list-create'),
    path('popular/', PopularPropertiesView.as_view(), name='popular-properties'),
    path('<int:pk>/', PropertyDetailView.as_view(), name='property-detail'),
]