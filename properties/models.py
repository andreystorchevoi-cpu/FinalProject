
from django.core.validators import MinValueValidator
from django.db import models
from django.conf import settings
from decimal import Decimal


class Property(models.Model):

    class PropertyType(models.TextChoices):
        APARTMENT = 'apartment', 'Apartment'
        HOUSE = 'house', 'House'
        STUDIO = 'studio', 'Studio'
        OTHER = 'other', 'Other'

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        INACTIVE = 'inactive', 'Inactive'

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='properties'
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )

    city = models.CharField(max_length=100)
    district = models.CharField(max_length=100)

    rooms = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )
    property_type = models.CharField(
        max_length=20,
        choices=PropertyType.choices
    )
    views_count = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.ACTIVE
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Property'
        verbose_name_plural = 'Properties'
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class PropertyView(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='property_views'
    )

    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name='user_views'
    )

    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Property view'
        verbose_name_plural = 'Property views'
        ordering = ['-viewed_at']

    def __str__(self):
        return f'{self.user_id} viewed {self.property_id}'

