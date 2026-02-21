from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.home, name='applications_home'),
    path('<int:pk>/', views.application_detail, name='application_detail'),
    path('<int:pk>/generate_mermaid/', views.generate_mermaid, name='generate_mermaid'),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)