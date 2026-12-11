from django.urls import path
from . import views

app_name = 'organization'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('profil/', views.profile_view, name='profile'),
]
