from django.urls import path
from .views import  progress_reports

urlpatterns = [
    path('api/roadmap/<int:roadmap_id>/progress-reports/', progress_reports),
]
