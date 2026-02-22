from django.urls import path
from . import views

urlpatterns = [
    path('', views.q_and_a_home, name='q_and_a_home'),
]