# roadmap/models.py
from django.db import models
from django.contrib.auth.models import User


class Feature(models.Model):
    """
    Individual feature entry in the roadmap.
    """
    id = models.CharField(max_length=255, primary_key=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    priority_score = models.FloatField(default=0.0)
    month_assigned = models.IntegerField(default=0)  # 0 = backlog
    cluster_name = models.CharField(max_length=255, blank=True)

    class Meta:
        managed = False  # Data will be stored inside Roadmap JSON


class Roadmap(models.Model):
    """
    Represents a product roadmap for a user/project.
    """
    title = models.CharField(max_length=255)
    features = models.JSONField(default=list)  # List of Feature dicts
    clustered_feedback = models.JSONField(default=dict)  # {cluster_name: [feedback]}
    competitor_features = models.JSONField(default=dict)  # {url: [features]}
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=50, default='Draft')
    created_at = models.DateTimeField(auto_now_add=True)


class ProgressReport(models.Model):
    """
    Stores progress tracking reports.
    """
    roadmap = models.ForeignKey(Roadmap, on_delete=models.CASCADE, related_name="progress_reports")
    progress_data = models.JSONField(default=dict)
    alerts = models.TextField(default='')
    created_at = models.DateTimeField(auto_now_add=True)
