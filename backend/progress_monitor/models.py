from django.db import models
from roadmap.models import Roadmap

class ProgressReport(models.Model):
    roadmap = models.ForeignKey(Roadmap, on_delete=models.CASCADE, related_name="monitoring_reports")
    sprint_name = models.CharField(max_length=255)
    velocity = models.IntegerField()
    completed_tasks = models.IntegerField()
    pending_tasks = models.IntegerField()
    blockers = models.JSONField(default=list)  # list of blockers
    overdue_tasks = models.JSONField(default=list)
    generated_at = models.DateTimeField(auto_now_add=True)

class StakeholderAlert(models.Model):
    roadmap = models.ForeignKey(Roadmap, on_delete=models.CASCADE, related_name="alerts")
    message = models.TextField()
    level = models.CharField(max_length=50, choices=[("info", "Info"), ("warning", "Warning"), ("critical", "Critical")])
    created_at = models.DateTimeField(auto_now_add=True)
    is_sent = models.BooleanField(default=False)
