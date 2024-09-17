from django.urls import path
from . import views

urlpatterns = [
    path('', views.get_name, name = 'home'),
    path('sf/', views.process, name='sf'),
]
