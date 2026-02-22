from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from applications.models import Application
from applications.services import MermaidService
import logging

logger = logging.getLogger(__name__)

def home(request):
    query = request.GET.get('q')
    app_type = request.GET.get('app_type')
    domain = request.GET.get('domain')
    criticality = request.GET.get('criticality')
    lifecycle = request.GET.get('lifecycle')

    applications = Application.objects.all()

    if query:
        applications = applications.filter(name__icontains=query)
    if app_type:
        applications = applications.filter(app_type=app_type)
    if domain:
        applications = applications.filter(domain=domain)
    if criticality:
        applications = applications.filter(criticality=criticality)
    if lifecycle:
        applications = applications.filter(lifecycle=lifecycle)

    # Get distinct values for filters
    app_types = Application.objects.values_list('app_type', flat=True).distinct().order_by('app_type')
    domains = Application.objects.values_list('domain', flat=True).distinct().order_by('domain')
    criticalities = Application.objects.values_list('criticality', flat=True).distinct().order_by('criticality')
    lifecycles = Application.objects.values_list('lifecycle', flat=True).distinct().order_by('lifecycle')

    context = {
        'applications': applications,
        'app_types': app_types,
        'domains': domains,
        'criticalities': criticalities,
        'lifecycles': lifecycles,
    }
    return render(request, 'applications.html', context)

def application_detail(request, pk):
    application = get_object_or_404(Application, pk=pk)
    return render(request, 'application.html', {'application': application})

@csrf_exempt
def generate_mermaid(request, pk):
    if request.method != "POST":
        logger.warning(f"Invalid request method: {request.method}")
        return JsonResponse({"error": "Invalid request method"}, status=405)

    application = get_object_or_404(Application, pk=pk)
    
    try:
        service = MermaidService(application)
        mermaid_code = service.generate_diagram()
        return JsonResponse({"mermaid_code": mermaid_code})
    except Exception as e:
        logger.error(f"Error generating diagram: {e}")
        return JsonResponse({"error": str(e)}, status=500)