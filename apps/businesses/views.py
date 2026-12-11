from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Business, BusinessCategory

def directory_view(request, category_slug=None):
    categories = BusinessCategory.objects.all().order_by('name')
    active_category = None

    queryset = Business.objects.filter(is_published=True).select_related('category')

    # Category filter
    if category_slug:
        active_category = get_object_or_404(BusinessCategory, slug=category_slug)
        queryset = queryset.filter(category=active_category)

    # Search filter
    search_query = request.GET.get('q', '').strip()
    if search_query:
        queryset = queryset.filter(
            Q(brand_name__icontains=search_query) |
            Q(owner_name__icontains=search_query) |
            Q(product_type__icontains=search_query) |
            Q(district__icontains=search_query)
        )

    # District filter if any
    district_filter = request.GET.get('kecamatan', '').strip()
    if district_filter:
        queryset = queryset.filter(district=district_filter)

    total_results = queryset.count()

    # Pagination: 12 per page
    paginator = Paginator(queryset, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Available districts
    districts = Business.objects.filter(is_published=True).values_list('district', flat=True).distinct().order_by('district')

    context = {
        'page_obj': page_obj,
        'businesses': page_obj.object_list,
        'categories': categories,
        'active_category': active_category,
        'search_query': search_query,
        'selected_district': district_filter,
        'districts': districts,
        'total_results': total_results,
    }
    return render(request, 'public/directory.html', context)


def business_detail_view(request, slug):
    business = get_object_or_404(
        Business.objects.prefetch_related('images').select_related('category'),
        slug=slug,
        is_published=True
    )
    
    # Related businesses in same category
    related_businesses = Business.objects.filter(
        category=business.category,
        is_published=True
    ).exclude(pk=business.pk)[:3]

    context = {
        'business': business,
        'related_businesses': related_businesses,
    }
    return render(request, 'public/business_detail.html', context)
