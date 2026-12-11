from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('pengurus/login/', views.login_view, name='login'),
    path('pengurus/logout/', views.logout_view, name='logout'),
]
