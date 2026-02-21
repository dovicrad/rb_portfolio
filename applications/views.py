from django.shortcuts import render, get_object_or_404
from applications.models import Application

def home(request):
    applications = Application.objects.all()
    return render(request, 'applications.html', {'applications': applications})

def application_detail(request, pk):
    application = get_object_or_404(Application, pk=pk)
    return render(request, 'application.html', {'application': application})