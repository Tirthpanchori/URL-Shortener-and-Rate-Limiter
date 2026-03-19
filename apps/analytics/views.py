from rest_framework import generics, permissions
from django.shortcuts import get_object_or_404
from .models import ClickEvent
from .serializers import ClickEventSerializer
from apps.shortener.models import ShortenedURL

class URLAnalyticsView(generics.ListAPIView):
    """
    GET /api/analytics/<short_code>/
    Returns click events for a specific shortened URL.
    Only accessible by the creator of the URL.
    """
    serializer_class = ClickEventSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        short_code = self.kwargs['short_code']
        url_obj = get_object_or_404(ShortenedURL, short_code=short_code, created_by=self.request.user)
        return ClickEvent.objects.filter(shortened_url=url_obj)
