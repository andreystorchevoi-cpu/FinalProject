
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.generics import get_object_or_404

from django.db.models import Q
from django.utils import timezone

from .models import Booking
from .serializers import BookingSerializer
from accounts.models import Profile


class BookingListCreateView(generics.ListCreateAPIView):

    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(
            Q(tenant=self.request.user) |
            Q(listing__owner=self.request.user)
        )

    def perform_create(self, serializer):
        profile = Profile.get_for_user(self.request.user)

        if profile.role != Profile.Role.TENANT:
            raise PermissionDenied(
                'Only tenants can create bookings.'
            )

        serializer.save(tenant=self.request.user)


class BookingStatusUpdateView(APIView):

    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):

        booking = get_object_or_404(
            Booking,
            pk=pk,
            listing__owner=request.user
        )

        new_status = request.data.get('status')

        if new_status not in ['confirmed', 'rejected', 'completed']:
            return Response(
                {'error': 'Invalid booking status.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_status in ['confirmed', 'rejected']:
            if booking.status != 'pending':
                return Response(
                    {'error': 'Only pending bookings can be updated.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        if new_status == 'confirmed':
            overlapping_bookings = Booking.objects.filter(
                listing=booking.listing,
                status='confirmed',
                start_date__lt=booking.end_date,
                end_date__gt=booking.start_date
            ).exclude(pk=booking.pk)

            if overlapping_bookings.exists():
                return Response(
                    {'error': 'These dates are already booked.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        if new_status == 'completed':
            if booking.status != 'confirmed':
                return Response(
                    {'error': 'Only confirmed bookings can be completed.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if booking.end_date >= timezone.localdate():
                return Response(
                    {'error': 'Booking can only be completed after the end date.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        booking.status = new_status
        booking.save()

        return Response(
            {
                'message': 'Booking status updated successfully.',
                'status': booking.status
            },
            status=status.HTTP_200_OK
        )


class BookingCancelView(APIView):

    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):

        booking = get_object_or_404(
            Booking,
            pk=pk,
            tenant=request.user
        )

        if booking.status not in ['pending', 'confirmed']:
            return Response(
                {'error': 'This booking cannot be cancelled.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if booking.start_date <= timezone.localdate():
            return Response(
                {'error': 'Booking can only be cancelled before the start date.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        booking.status = 'cancelled'
        booking.save()

        return Response(
            {
                'message': 'Booking cancelled successfully.',
                'status': booking.status
            },
            status=status.HTTP_200_OK
        )
