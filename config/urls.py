"""
Root URL Configuration for PPKM Kabupaten Bandung
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('django-admin/', admin.site.urls),
    
    # Public & Organization
    path('', include('apps.organization.urls')),
    
    # Businesses & Directory
    path('', include('apps.businesses.urls')),
    
    # Activities
    path('', include('apps.activities.urls')),
    
    # Accounts & Admin Login
    path('', include('apps.accounts.urls')),
    
    # Admin Dashboard & Management
    path('', include('apps.dashboard.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
