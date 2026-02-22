from django.shortcuts import render
from django.db.models import Count, Q
from applications.models import Application, Environment, TechDebt

def home(request):
    total_apps = Application.objects.count()
    apps_by_type = Application.objects.values('app_type').annotate(count=Count('app_type'))
    apps_by_criticality = Application.objects.values('criticality').annotate(count=Count('criticality'))
    apps_by_domain = Application.objects.values('domain').annotate(count=Count('domain'))
    envs_by_hosting = Environment.objects.values('hosting').annotate(count=Count('hosting'))

    # Calculate critical apps count (assuming 'High' and 'Critical' are the keys)
    critical_apps_count = Application.objects.filter(Q(criticality__iexact='High') | Q(criticality__iexact='Critical')).count()
    
    # Calculate cloud envs count
    cloud_envs_count = Environment.objects.filter(hosting__iexact='Cloud').count()

    # Calculate tech debt count
    tech_debt_count = TechDebt.objects.count()

    context = {
        'total_apps': total_apps,
        'critical_apps_count': critical_apps_count,
        'cloud_envs_count': cloud_envs_count,
        'tech_debt_count': tech_debt_count,
        'apps_by_type': apps_by_type,
        'apps_by_criticality': apps_by_criticality,
        'apps_by_domain': apps_by_domain,
        'envs_by_hosting': envs_by_hosting,
    }
    return render(request, 'dashboard.html', context)
