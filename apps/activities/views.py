from django.shortcuts import render, get_object_or_404
from .models import Activity

def activities_view(request):
    activities = Activity.objects.filter(is_published=True).order_by('-date')
    context = {
        'activities': activities,
    }
    return render(request, 'public/activities.html', context)

def activity_detail_view(request, slug):
    activity = get_object_or_404(Activity, slug=slug, is_published=True)
    other_activities = Activity.objects.filter(is_published=True).exclude(pk=activity.pk).order_by('-date')[:3]
    context = {
        'activity': activity,
        'other_activities': other_activities,
    }
    return render(request, 'public/activity_detail.html', context)
