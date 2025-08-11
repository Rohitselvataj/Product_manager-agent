from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from datetime import datetime, timedelta
import os
import warnings
import numpy as np
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langgraph.graph import StateGraph, END
from typing import TypedDict, List
import pdfplumber
from faiss import IndexFlatL2

# Suppress PDFPlumber warnings
warnings.filterwarnings("ignore", category=UserWarning, module="pdfplumber.page")

os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")
embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")

class AgentState(TypedDict):
    job_desc: str
    resumes: List[str]
    parsed_resumes: List[dict]
    scores: List[float]
    ranked_candidates: List[dict]
    schedule: List[str]

def parse_resume(resume_path: str) -> dict:
    with pdfplumber.open(resume_path) as pdf:
        text = "".join(page.extract_text() for page in pdf.pages if page.extract_text())
    return {"name": "Candidate", "text": text, "skills": text.split()}

def compute_similarity(job_desc: str, resume_texts: List[str]) -> List[float]:
    job_emb = embeddings.embed_query(job_desc)
    resume_embs = embeddings.embed_documents(resume_texts)
    index = IndexFlatL2(len(job_emb))
    index.add(np.array([job_emb]))
    distances, _ = index.search(np.array(resume_embs), k=1)
    return [1 - d[0] for d in distances]

def rank_candidates(scores: List[float], parsed_resumes: List[dict]) -> List[dict]:
    ranked = sorted(zip(parsed_resumes, scores), key=lambda x: x[1], reverse=True)
    return [{"candidate": c[0], "score": c[1]} for c in ranked]

def schedule_interviews(ranked: List[dict]) -> List[str]:
    """Schedule interviews on Google Calendar for top 3 candidates."""
    SCOPES = ['https://www.googleapis.com/auth/calendar.events']
    creds = None
    token_path = 'token.json'
    credentials_path = os.getenv('GOOGLE_CLIENT_CREDENTIALS_PATH', 'credentials.json')

    try:
        # Load or generate credentials
        if os.path.exists(token_path):
            creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        if not creds or not creds.valid:
            if not os.path.exists(credentials_path):
                raise FileNotFoundError(f"Credentials file not found at {credentials_path}")
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=8080)  # Fixed port for consistency
            with open(token_path, 'w') as token:
                token.write(creds.to_json())

        service = build('calendar', 'v3', credentials=creds)

        # Schedule interviews
        schedules = []
        start_time = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0) + timedelta(days=1)
        for i, candidate in enumerate(ranked[:3]):
            event_start = start_time + timedelta(hours=i)
            event_end = event_start + timedelta(hours=1)
            event = {
                'summary': f'Interview with {candidate["candidate"]["name"]}',
                'description': f'Interview for job, candidate score: {candidate["score"]}',
                'start': {
                    'dateTime': event_start.isoformat(),
                    'timeZone': 'UTC',
                },
                'end': {
                    'dateTime': event_end.isoformat(),
                    'timeZone': 'UTC',
                },
            }
            event = service.events().insert(calendarId='primary', body=event).execute()
            schedules.append(f"Scheduled interview for {candidate['candidate']['name']} on {event_start.strftime('%Y-%m-%d %H:%M')}")
        return schedules
    except Exception as e:
        print(f"Error scheduling interviews: {str(e)}")
        return [f"Failed to schedule interview for {c['candidate']['name']}: {str(e)}" for c in ranked[:3]]

def parse_node(state: AgentState):
    parsed = [parse_resume(r) for r in state["resumes"]]
    return {"parsed_resumes": parsed}

def similarity_node(state: AgentState):
    texts = [p["text"] for p in state["parsed_resumes"]]
    scores = compute_similarity(state["job_desc"], texts)
    return {"scores": scores}

def rank_node(state: AgentState):
    ranked = rank_candidates(state["scores"], state["parsed_resumes"])
    return {"ranked_candidates": ranked}

def schedule_node(state: AgentState):
    schedule = schedule_interviews(state["ranked_candidates"])
    return {"schedule": schedule}

workflow = StateGraph(state_schema=AgentState)
workflow.add_node("parse", parse_node)
workflow.add_node("similarity", similarity_node)
workflow.add_node("rank", rank_node)
workflow.add_node("schedule", schedule_node)

workflow.add_edge("parse", "similarity")
workflow.add_edge("similarity", "rank")
workflow.add_edge("rank", "schedule")
workflow.add_edge("schedule", END)

workflow.set_entry_point("parse")
agent_graph = workflow.compile()