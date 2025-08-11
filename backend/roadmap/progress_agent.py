# roadmap/progress_agent.py
import os
import requests
from bs4 import BeautifulSoup
from jira import JIRA
from typing import TypedDict, List, Dict
from datetime import datetime
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, END

# Environment setup
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")
llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")

# --- State ---
class RoadmapState(TypedDict):
    feedback: List[str]
    feature_requests: List[str]
    team_capacity: str
    competitor_urls: List[str]
    competitor_features: Dict[str, List[str]]
    clustered_feedback: Dict[str, List[str]]
    prioritized_features: List[Dict]
    jira_project: str
    roadmap: Dict[str, List[Dict]]
    alerts: List[str]
    report: Dict

# --- Node 1: Cluster user feedback ---
def cluster_feedback_node(state: RoadmapState):
    prompt = (
        "Cluster the following user feedback into main pain points:\n"
        f"{state.get('feedback', [])}\n"
        "Return JSON: {cluster_name: [feedback_items]}"
    )
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        clusters = eval(response.content) if hasattr(response, "content") else {}
        return {"clustered_feedback": clusters}
    except Exception as e:
        return {"alerts": state.get("alerts", []) + [f"Feedback clustering failed: {e}"]}

# --- Node 2: Scrape competitor features ---
def scrape_competitors_node(state: RoadmapState):
    alerts = []
    features_map = {}
    for url in state.get("competitor_urls", []):
        try:
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            features = [li.get_text(strip=True) for li in soup.find_all("li") if li.get_text(strip=True)]
            features_map[url] = features
        except Exception as e:
            alerts.append(f"Failed to scrape {url}: {e}")
    return {"competitor_features": features_map, "alerts": alerts}

# --- Node 3: Prioritize features using RICE scoring ---
def prioritize_features_node(state: RoadmapState):
    competitor_data = state.get("competitor_features", {})
    clusters = state.get("clustered_feedback", {})
    feature_requests = state.get("feature_requests", [])

    prompt = (
        "Prioritize the following potential features using RICE scoring:\n"
        f"Feature requests: {feature_requests}\n"
        f"Pain points: {clusters}\n"
        f"Competitor data: {competitor_data}\n"
        "Return a JSON list of features with {name, description, score}"
    )
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        features = eval(response.content) if hasattr(response, "content") else []
        return {"prioritized_features": features}
    except Exception as e:
        return {"alerts": state.get("alerts", []) + [f"Feature prioritization failed: {e}"]}

# --- Node 4: Create a 3-month Kanban roadmap ---
def create_roadmap_node(state: RoadmapState):
    prioritized = state.get("prioritized_features", [])
    roadmap = {"Backlog": [], "Month 1": [], "Month 2": [], "Month 3": []}

    try:
        # Simple round-robin allocation
        month = 1
        for feat in prioritized:
            if month > 3:
                roadmap["Backlog"].append(feat)
            else:
                roadmap[f"Month {month}"].append(feat)
                month += 1
    except Exception as e:
        return {"alerts": state.get("alerts", []) + [f"Roadmap creation failed: {e}"]}

    return {"roadmap": roadmap}

# --- Node 5: Sync with Jira ---
def sync_jira_node(state: RoadmapState):
    jira_server = os.getenv("JIRA_SERVER")
    jira_user = os.getenv("JIRA_USER")
    jira_token =  "ATATT3xFfGF0nC1oWJSrYE-OG49iV0zIZ2Z8s_ZDnWCyH1DOHd8LfNK2EhLTIUYjatO00Eo4Rsg-G-ZhoZeKQJi1YBT0DC2hI47evfSSI71LzngI6XvgQnFxkclVYrGW6QsjKy2PfTgZwAITiTm9do4dGRzqGCP8KNRi49nVk2RvP6jkfQXiV94=B69C9EFD"
    if not all([jira_server, jira_user, jira_token]):
        return {"alerts": state.get("alerts", []) + ["Jira credentials missing"]}

    try:
        jira = JIRA(server=jira_server, basic_auth=(jira_user, jira_token))
        created = []
        for month, feats in state.get("roadmap", {}).items():
            for feature in feats:
                issue = jira.create_issue(
                    project=state["jira_project"],
                    summary=feature.get("name"),
                    description=feature.get("description", ""),
                    issuetype={"name": "Task"}
                )
                created.append(issue.key)
        return {"alerts": state.get("alerts", []) + [f"Jira sync successful: {len(created)} issues created"]}
    except Exception as e:
        return {"alerts": state.get("alerts", []) + [f"Jira sync failed: {e}"]}

# --- Node 6: Generate report ---
def generate_report_node(state: RoadmapState):
    report = {
        "clustered_feedback": state.get("clustered_feedback", {}),
        "competitor_features": state.get("competitor_features", {}),
        "prioritized_features": state.get("prioritized_features", []),
        "roadmap": state.get("roadmap", {}),
        "alerts": state.get("alerts", []),
        "generated_at": datetime.now().isoformat()
    }
    return {"report": report}

# --- Workflow ---
roadmap_workflow = StateGraph(state_schema=RoadmapState)

roadmap_workflow.add_node("cluster_feedback", cluster_feedback_node)
roadmap_workflow.add_node("scrape_competitors", scrape_competitors_node)
roadmap_workflow.add_node("prioritize_features", prioritize_features_node)
roadmap_workflow.add_node("create_roadmap", create_roadmap_node)
roadmap_workflow.add_node("sync_jira", sync_jira_node)
roadmap_workflow.add_node("generate_report", generate_report_node)

roadmap_workflow.add_edge("cluster_feedback", "scrape_competitors")
roadmap_workflow.add_edge("scrape_competitors", "prioritize_features")
roadmap_workflow.add_edge("prioritize_features", "create_roadmap")
roadmap_workflow.add_edge("create_roadmap", "sync_jira")
roadmap_workflow.add_edge("sync_jira", "generate_report")
roadmap_workflow.add_edge("generate_report", END)

roadmap_workflow.set_entry_point("cluster_feedback")
roadmap_agent_graph = roadmap_workflow.compile()
