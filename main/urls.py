from django.urls import path
from . import views

urlpatterns = [
    path('check-status/<task_id>/', views.video_status, name='video_status'),
    path('processing/<task_id>/<s>', views.processing_view, name='processing'),
    path('', views.get_name, name = 'home'),
    path('sf/', views.process, name='sf'),
]
