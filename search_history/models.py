from django.db import models
from django.conf import settings


class SearchQuery(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='search_queries'
    )

    query = models.CharField(max_length=255)

    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        verbose_name = 'Search query'
        verbose_name_plural = 'Search queries'
        ordering = ['-created_at']

    def __str__(self):
        return self.query
