from django.db import models
from django.conf import settings
from django.utils import timezone


class ShortenedURL(models.Model):
    """
    Core model.  The short_code is either:
      - auto-generated: base62(self.pk) — set in save() after the first INSERT
      - user-supplied:  stored directly as custom_slug, used as short_code too
    """

    original_url = models.URLField(max_length=2048)
    short_code = models.CharField(max_length=30, unique=True, db_index=True)
    custom_slug = models.CharField(max_length=30, blank=True, null=True, unique=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="shortened_urls",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "shortened_urls"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.short_code} → {self.original_url[:60]}"

    @property
    def is_expired(self) -> bool:
        if self.expires_at is None:
            return False
        return timezone.now() >= self.expires_at

    @property
    def short_url(self) -> str:
        from django.conf import settings
        return f"{settings.BASE_URL}/{self.short_code}"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new and not self.short_code:
            from apps.shortener.utils import encode_base62
            if self.custom_slug:
                self.short_code = self.custom_slug
            else:
                self.short_code = encode_base62(self.pk)
            super().save(update_fields=['short_code'])
