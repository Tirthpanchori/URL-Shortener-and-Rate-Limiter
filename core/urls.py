from django.contrib import admin
from django.urls import path, include
from apps.shortener.views import RedirectURLView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('apps.users.urls')),
    path('api/urls/', include('apps.shortener.urls')),
    path('api/analytics/', include('apps.analytics.urls')),
    
    # Needs to be at the bottom so it doesn't accidentally catch 'api/...' etc
    path('<str:short_code>/', RedirectURLView.as_view(), name='redirect-url'),
]
