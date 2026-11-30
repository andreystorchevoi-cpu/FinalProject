from django.urls import path
from .views import SearchQueryListView, PopularSearchQueriesView

urlpatterns = [
    path('', SearchQueryListView.as_view(), name='search-history'),
    path('popular/', PopularSearchQueriesView.as_view(), name='popular-searches'),
]