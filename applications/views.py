from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from applications.models import Application
from applications.services import MermaidService
import logging

logger = logging.getLogger(__name__)

def home(request):
    applications = Application.objects.all()
    return render(request, 'applications.html', {'applications': applications})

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