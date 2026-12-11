from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # Dashboard Overview (Page 9)
    path('pengurus/dashboard/', views.dashboard_view, name='index'),

    # Member Management (Page 10)
    path('pengurus/anggota/', views.member_list_view, name='members'),
    path('pengurus/anggota/tambah/', views.member_create_view, name='member_create'),
    path('pengurus/anggota/<int:pk>/edit/', views.member_edit_view, name='member_edit'),
    path('pengurus/anggota/<int:pk>/hapus/', views.member_delete_view, name='member_delete'),

    # Business Profile Showcase Editor (Pages 11 & 12)
    path('pengurus/profil-usaha/', views.business_profile_editor_view, name='business_profile'),
    path('pengurus/profil-usaha/<int:pk>/foto/upload/', views.business_image_upload_view, name='business_image_upload'),
    path('pengurus/profil-usaha/<int:pk>/foto/<int:image_id>/hapus/', views.business_image_delete_view, name='business_image_delete'),

    # Activity Management (Page 13)
    path('pengurus/kegiatan/', views.activity_list_view, name='activities'),
    path('pengurus/kegiatan/tambah/', views.activity_create_view, name='activity_create'),
    path('pengurus/kegiatan/<int:pk>/edit/', views.activity_edit_view, name='activity_edit'),
    path('pengurus/kegiatan/<int:pk>/hapus/', views.activity_delete_view, name='activity_delete'),

    # Company Profile Management (Page 14)
    path('pengurus/company-profile/', views.company_profile_view, name='company_profile'),
    path('pengurus/struktur-pengurus/', views.org_members_list_view, name='org_members'),
    path('pengurus/struktur-pengurus/tambah/', views.member_org_create_view, name='member_org_create'),
    path('pengurus/struktur-pengurus/<int:pk>/edit/', views.member_org_edit_view, name='member_org_edit'),
    path('pengurus/struktur-pengurus/<int:pk>/hapus/', views.member_org_delete_view, name='member_org_delete'),
]
