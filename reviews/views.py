from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.utils import timezone

from .models import Review
from .serializers import ReviewSerializer
from bookings.models import Booking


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

        property_id = self.request.data.get('property')

        booking = Booking.objects.filter(
            listing_id=property_id,
            tenant=self.request.user,
            status='completed',
            end_date__lt=timezone.localdate()
        ).first()

        if booking is None:
            from rest_framework.exceptions import ValidationError

            raise ValidationError(
                'You can only review a property after completing a rental.'
            )

        if Review.objects.filter(
                listing_id=property_id,
            tenant=self.request.user
        ).exists():
            from rest_framework.exceptions import ValidationError

            raise ValidationError(
                'You have already reviewed this property.'
            )

        serializer.save(tenant=self.request.user)
