from django.urls import path
from . import views

app_name = 'businesses'

urlpatterns = [
    path('direktori/', views.directory_view, name='directory'),
    path('direktori/<slug:category_slug>/', views.directory_view, name='category_directory'),
    path('usaha/<slug:slug>/', views.business_detail_view, name='detail'),
]
