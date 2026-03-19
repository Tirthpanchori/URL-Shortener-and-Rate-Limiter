from django.shortcuts import get_object_or_404, redirect
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated

from .models import ShortenedURL
from .serializers import ShortenedURLSerializer
from apps.analytics.models import ClickEvent

class ShortenedURLViewSet(viewsets.ModelViewSet):
    """
    API endpoints for managing shortened URLs.
    Users can create and view their own links.
    """
    serializer_class = ShortenedURLSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return ShortenedURL.objects.filter(created_by=user)
        return ShortenedURL.objects.none()

    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return [IsAuthenticated()]


class RedirectURLView(APIView):
    """
    Handle checking the short code and redirecting to the original URL.
    Also handles logging the click event.
    """
    permission_classes = [AllowAny]
    
    def get(self, request, short_code):
        url_obj = get_object_or_404(ShortenedURL, short_code=short_code)
        
        # Check if expired
        if url_obj.is_expired or not url_obj.is_active:
            return Response({"error": "This link has expired or is inactive."}, status=status.HTTP_410_GONE)
            
        # Log click
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
            
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        ClickEvent.objects.create(
            shortened_url=url_obj,
            ip_address=ip,
            user_agent=user_agent
        )
        
        return redirect(url_obj.original_url)
