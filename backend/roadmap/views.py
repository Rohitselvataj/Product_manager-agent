# roadmap/views.py
import uuid
import logging
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Roadmap, ProgressReport
from .progress_agent import roadmap_agent_graph  # Updated import for new workflow

logger = logging.getLogger(__name__)


class RunRoadmapAgentView(APIView):
    """
    Runs the Roadmap Agent to generate a 3-month Kanban roadmap.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        feedback = request.data.get('feedback', [])
        feature_requests = request.data.get('feature_requests', [])
        team_capacity = request.data.get('team_capacity', 'Default capacity')
        competitor_urls = request.data.get('competitor_urls', [])
        jira_project = request.data.get('jira_project', 'DEFAULT_PROJECT')
        roadmap_id = request.data.get('roadmap_id')

        state = {
            "feedback": feedback,
            "feature_requests": feature_requests,
            "team_capacity": team_capacity,
            "competitor_urls": competitor_urls,
            "jira_project": jira_project,
            "alerts": []
        }

        try:
            result = roadmap_agent_graph.invoke(state, config={"callbacks": []})
        except Exception as e:
            logger.exception("Roadmap agent failed")
            return Response({"error": "Agent failed to run", "details": str(e)}, status=500)

        roadmap_data = result.get("roadmap", {})
        clustered_feedback = result.get("clustered_feedback", {})
        competitor_features = result.get("competitor_features", {})

        # Convert roadmap to feature list with month assignment
        features_list = []
        for section, feats in roadmap_data.items():
            month = 0
            if section.lower().startswith("month"):
                try:
                    month = int(section.split()[1])
                except Exception:
                    month = 0
            for f in feats:
                features_list.append({
                    "id": str(uuid.uuid4()),
                    "name": f.get("name", "Unnamed Feature"),
                    "description": f.get("description", ""),
                    "priority_score": f.get("score", 0),
                    "month_assigned": month,
                    "cluster_name": f.get("cluster", "")
                })

        try:
            if roadmap_id:
                roadmap_obj = get_object_or_404(Roadmap, id=roadmap_id, user=request.user)
                roadmap_obj.features = features_list
                roadmap_obj.clustered_feedback = clustered_feedback
                roadmap_obj.competitor_features = competitor_features
                roadmap_obj.status = "Updated"
                roadmap_obj.save()
            else:
                roadmap_obj = Roadmap.objects.create(
                    title="Product Roadmap",
                    features=features_list,
                    clustered_feedback=clustered_feedback,
                    competitor_features=competitor_features,
                    user=request.user
                )
        except Exception as e:
            logger.exception("Error saving roadmap to database")
            return Response({"error": "Failed to save roadmap", "details": str(e)}, status=500)

        return Response({
            "roadmap_id": str(roadmap_obj.id),
            "roadmap": roadmap_data,
            "clustered_feedback": clustered_feedback,
            "competitor_features": competitor_features
        })


class RunProgressAgentView(APIView):
    """
    Runs the Progress Agent to track roadmap execution.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        roadmap_id = request.data.get("roadmap_id")
        jira_project = request.data.get("jira_project", "DEFAULT_PROJECT")

        roadmap_obj = get_object_or_404(Roadmap, id=roadmap_id, user=request.user)

        roadmap_dict = {"Backlog": [], "Month 1": [], "Month 2": [], "Month 3": []}
        for feat in roadmap_obj.features:
            month = feat.get("month_assigned", 0)
            target = "Backlog" if month == 0 else f"Month {month}"
            roadmap_dict[target].append({
                "name": feat.get("name", "Unnamed Feature"),
                "score": feat.get("priority_score", 0)
            })

        state = {
            "roadmap": roadmap_dict,
            "jira_project": jira_project,
            "alerts": []
        }

        try:
            from .progress_agent import progress_agent_graph
            result = progress_agent_graph.invoke(state, config={"callbacks": []})
        except Exception as e:
            logger.exception("Progress agent failed")
            return Response({"error": "Progress agent failed", "details": str(e)}, status=500)

        report = result.get("report", {})
        alerts = result.get("alerts", [])

        if not report:
            return Response({"error": "No progress report generated"}, status=500)

        try:
            ProgressReport.objects.create(
                roadmap=roadmap_obj,
                progress_data=report,
                alerts="\n".join(alerts)
            )
        except Exception as e:
            logger.exception("Error saving progress report to database")
            return Response({"error": "Failed to save progress report", "details": str(e)}, status=500)

        return Response(report)
