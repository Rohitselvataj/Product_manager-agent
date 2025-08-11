# roadmap/urls.py
from django.urls import path
from .views import RunRoadmapAgentView, RunProgressAgentView

urlpatterns = [
    path('run-agent/', RunRoadmapAgentView.as_view(), name='run_roadmap_agent'),
    path('run-progress/', RunProgressAgentView.as_view(), name='run_progress_agent'),
]