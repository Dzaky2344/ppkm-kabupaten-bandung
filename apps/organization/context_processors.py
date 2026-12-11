from .models import CompanyProfile
from apps.businesses.models import Business, BusinessCategory

def company_context(request):
    profile = CompanyProfile.objects.first()
    if not profile:
        profile = CompanyProfile()
    
    total_businesses = Business.objects.filter(is_published=True).count()
    kuliner_count = Business.objects.filter(is_published=True, category__name='Kuliner').count()
    craft_count = Business.objects.filter(is_published=True, category__name='Craft').count()
    fashion_count = Business.objects.filter(is_published=True, category__name='Fashion').count()

    return {
        'company': profile,
        'stat_total': total_businesses,
        'stat_kuliner': kuliner_count,
        'stat_craft': craft_count,
        'stat_fashion': fashion_count,
    }
