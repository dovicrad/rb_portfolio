from django.shortcuts import render
from django.db.models import Count, Q
from applications.models import Application, Environment, TechDebt, Risk

def home(request):
    total_apps = Application.objects.count()
    apps_by_type = Application.objects.values('app_type').annotate(count=Count('app_type'))
    apps_by_criticality = Application.objects.values('criticality').annotate(count=Count('criticality'))
    apps_by_domain = Application.objects.values('domain').annotate(count=Count('domain'))
    
    # Calculate apps by hosting (Cloud, On-prem, Hybrid)
    apps_by_hosting_data = {}
    all_apps = Application.objects.prefetch_related('environments')
    
    for app in all_apps:
        envs = app.environments.all()
        if not envs:
            continue
            
        # Normalize hosting strings
        hosting_types = set()
        for env in envs:
            if env.hosting:
                val = env.hosting.strip()
                if val.lower() == 'cloud':
                    hosting_types.add('Cloud')
                elif val.lower() in ['on-prem', 'onprem', 'on premise', 'on-premise']:
                    hosting_types.add('On-prem')
                else:
                    hosting_types.add(val)
        
        if not hosting_types:
            continue
            
        if len(hosting_types) > 1:
            category = 'Hybrid'
        else:
            category = list(hosting_types)[0]
            
        apps_by_hosting_data[category] = apps_by_hosting_data.get(category, 0) + 1

    apps_by_hosting = [{'hosting': k, 'count': v} for k, v in apps_by_hosting_data.items()]

    # Calculate critical apps count (assuming 'High' and 'Critical' are the keys)
    critical_apps_count = Application.objects.filter(Q(criticality__iexact='High') | Q(criticality__iexact='Critical')).count()
    
    # Calculate cloud apps count
    cloud_apps_count = Application.objects.filter(environments__hosting__iexact='Cloud').distinct().count()

    # Calculate tech debt count
    tech_debt_count = TechDebt.objects.count()

    # Calculate risk count
    risk_count = Risk.objects.count()

    context = {
        'total_apps': total_apps,
        'critical_apps_count': critical_apps_count,
        'cloud_apps_count': cloud_apps_count,
        'tech_debt_count': tech_debt_count,
        'risk_count': risk_count,
        'apps_by_type': apps_by_type,
        'apps_by_criticality': apps_by_criticality,
        'apps_by_domain': apps_by_domain,
        'apps_by_hosting': apps_by_hosting,
    }
    return render(request, 'dashboard.html', context)
