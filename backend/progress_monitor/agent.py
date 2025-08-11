from .models import ProgressReport, StakeholderAlert
from roadmap.models import Roadmap
from .services import JiraAPI
from django.utils import timezone

def run_progress_monitor(roadmap_id):
    roadmap = Roadmap.objects.get(id=roadmap_id)

    jira = JiraAPI()
    sprint_data = jira.get_sprint_data(board_id=roadmap.jira_board_id)
    latest_sprint = sprint_data['values'][0]
    
    issues = jira.get_sprint_issues(latest_sprint['id'])

    completed = [i for i in issues['issues'] if i['fields']['status']['name'] == 'Done']
    pending = [i for i in issues['issues'] if i['fields']['status']['name'] != 'Done']
    blockers = [i['fields']['summary'] for i in pending if 'Blocked' in i['fields']['labels']]
    overdue = [i['fields']['summary'] for i in pending if i['fields']['duedate'] and i['fields']['duedate'] < str(timezone.now().date())]

    report = ProgressReport.objects.create(
        roadmap=roadmap,
        sprint_name=latest_sprint['name'],
        velocity=len(completed),
        completed_tasks=len(completed),
        pending_tasks=len(pending),
        blockers=blockers,
        overdue_tasks=overdue
    )

    # Generate alerts if needed
    if overdue or blockers:
        StakeholderAlert.objects.create(
            roadmap=roadmap,
            message=f"{len(overdue)} overdue tasks, {len(blockers)} blockers detected.",
            level="warning" if blockers else "info"
        )

    return report
