from django.shortcuts import render
from django.db.models import Count
from applications.models import Application

def home(request):
    total_apps = Application.objects.count()
    apps_by_type = Application.objects.values('app_type').annotate(count=Count('app_type'))
    apps_by_criticality = Application.objects.values('criticality').annotate(count=Count('criticality'))
    apps_by_domain = Application.objects.values('domain').annotate(count=Count('domain'))

    context = {
        'total_apps': total_apps,
        'apps_by_type': apps_by_type,
        'apps_by_criticality': apps_by_criticality,
        'apps_by_domain': apps_by_domain,
    }
    return render(request, 'dashboard.html', context)