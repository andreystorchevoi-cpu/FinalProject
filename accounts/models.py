from django.db import models
from django.conf import settings

class Profile(models.Model):

    class Role(models.TextChoices):
        TENANT = 'tenant', 'Tenant'
        LANDLORD = 'landlord', 'Landlord'

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.TENANT
    )

    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        verbose_name = 'Profile'
        verbose_name_plural = 'Profiles'
        ordering = ['created_at']

    @classmethod
    def get_for_user(cls, user):
        profile, created = cls.objects.get_or_create(
            user=user
        )
        return profile

    def __str__(self):
        return f'Profile {self.user_id}'
