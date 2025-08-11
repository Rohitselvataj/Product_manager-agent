from rest_framework.views import APIView
from rest_framework.response import Response
from django.http import JsonResponse
from .services import JiraAPI
def progress_reports(request, roadmap_id):
    jira = JiraAPI()

    # For demo, assume roadmap_id maps to a Jira board_id
    board_id = roadmap_id  

    try:
        sprint_data = jira.get_sprint_data(board_id)
        reports = []

        for sprint in sprint_data.get("values", []):
            sprint_id = sprint["id"]
            sprint_name = sprint["name"]

            issues = jira.get_sprint_issues(sprint_id)
            completed = 0
            pending = 0

            for issue in issues.get("issues", []):
                status = issue["fields"]["status"]["name"].lower()
                if status in ("done", "closed"):
                    completed += 1
                else:
                    pending += 1

            reports.append({
                "sprint_name": sprint_name,
                "completed_tasks": completed,
                "pending_tasks": pending
            })

        return JsonResponse(reports, safe=False)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

