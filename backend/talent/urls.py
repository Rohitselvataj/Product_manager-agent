from django.urls import path
from .views import RunAgentView

urlpatterns = [
    path('run-agent/', RunAgentView.as_view(), name='run_agent'),
]