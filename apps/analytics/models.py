from django.db import models
from apps.shortener.models import ShortenedURL


class ClickEvent(models.Model):
    shortened_url = models.ForeignKey(ShortenedURL, on_delete=models.CASCADE, related_name="clicks")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "click_events"
        ordering = ["-timestamp"]

    def __str__(self):
        return f"Click on {self.shortened_url.short_code} at {self.timestamp}"
