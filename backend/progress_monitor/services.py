import requests
from django.conf import settings

class JiraAPI:
    def __init__(self):
        self.base_url = settings.JIRA_BASE_URL
        self.auth = (settings.JIRA_EMAIL, settings.JIRA_API_TOKEN)

    def get_sprint_data(self, board_id):
        url = f"{self.base_url}/rest/agile/1.0/board/{board_id}/sprint"
        resp = requests.get(url, auth=self.auth)
        resp.raise_for_status()
        return resp.json()

    def get_sprint_issues(self, sprint_id):
        url = f"{self.base_url}/rest/agile/1.0/sprint/{sprint_id}/issue"
        resp = requests.get(url, auth=self.auth)
        resp.raise_for_status()
        return resp.json()
