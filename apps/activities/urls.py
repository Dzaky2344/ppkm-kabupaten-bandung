from django.urls import path
from . import views

app_name = 'activities'

urlpatterns = [
    path('kegiatan/', views.activities_view, name='list'),
    path('kegiatan/<slug:slug>/', views.activity_detail_view, name='detail'),
]
