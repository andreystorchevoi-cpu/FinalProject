
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, AllowAny

from .models import Review
from .serializers import ReviewSerializer


class ReviewListCreateView(generics.ListCreateAPIView):

    serializer_class = ReviewSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated()]

        return [AllowAny()]

    def get_queryset(self):
        queryset = Review.objects.all()

        property_id = self.request.query_params.get('property')

        if property_id:
            queryset = queryset.filter(listing_id=property_id)

        return queryset

    def perform_create(self, serializer):
        booking = serializer.validated_data['booking']

        serializer.save(
            tenant=self.request.user,
            listing=booking.listing
        )

