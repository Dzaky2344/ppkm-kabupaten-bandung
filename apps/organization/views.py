from django.shortcuts import render
from .models import CompanyProfile, OrganizationMember
from apps.businesses.models import Business, BusinessCategory
from apps.activities.models import Activity

def home_view(request):
    profile = CompanyProfile.objects.first()
    if not profile:
        profile = CompanyProfile()

    categories = BusinessCategory.objects.all()
    featured_activity = Activity.objects.filter(is_published=True).order_by('-date').first()
    
    # 3 Category cards with sample representative businesses
    kuliner_sample = Business.objects.filter(category__name='Kuliner', is_published=True).first()
    craft_sample = Business.objects.filter(category__name='Craft', is_published=True).first()
    fashion_sample = Business.objects.filter(category__name='Fashion', is_published=True).first()

    context = {
        'profile': profile,
        'categories': categories,
        'featured_activity': featured_activity,
        'kuliner_sample': kuliner_sample,
        'craft_sample': craft_sample,
        'fashion_sample': fashion_sample,
    }
    return render(request, 'public/home.html', context)

def profile_view(request):
    profile = CompanyProfile.objects.first()
    if not profile:
        profile = CompanyProfile()

    members = OrganizationMember.objects.all().order_by('display_order', 'id')

    # Parse mission lines
    mission_items = [m.strip().lstrip('1234567890. ') for m in profile.mission.split('\n') if m.strip()]

    context = {
        'profile': profile,
        'members': members,
        'mission_items': mission_items,
    }
    return render(request, 'public/profile.html', context)
