from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import SearchQuery
from .serializers import SearchQuerySerializer
from django.db.models import Count
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny


class SearchQueryListView(generics.ListAPIView):

    serializer_class = SearchQuerySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SearchQuery.objects.filter(
            user=self.request.user
        )

class PopularSearchQueriesView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):

        popular_queries = SearchQuery.objects.values(
            'query'
        ).annotate(
            total=Count('id')
        ).order_by('-total')[:10]

        return Response(popular_queries)