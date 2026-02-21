from django.shortcuts import render
from applications.models import Application

def home(request):
    applications = Application.objects.all()
    return render(request, 'home.html', {'applications': applications})