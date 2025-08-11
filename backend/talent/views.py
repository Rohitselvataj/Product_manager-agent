from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import JobDescription, Candidate
from .agent import agent_graph
from django.core.files.storage import FileSystemStorage
import os

class RunAgentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        job_desc = request.data.get('job_desc')
        resumes = request.FILES.getlist('resumes')  # Multiple PDFs

        # Save job
        job = JobDescription.objects.create(title="Job", description=job_desc, user=request.user)

        # Save resumes temporarily
        fs = FileSystemStorage()
        resume_paths = [fs.save(r.name, r) for r in resumes]
        resume_paths = [os.path.join(fs.location, p) for p in resume_paths]

        # Run LangGraph agent
        state = {"job_desc": job_desc, "resumes": resume_paths}
        config = {"callbacks": []}
        result = agent_graph.invoke(state, config=config)

        # Save candidates
        for cand in result["ranked_candidates"]:
            Candidate.objects.create(
                name=cand["candidate"]["name"],
                resume_text=cand["candidate"]["text"],
                fit_score=cand["score"],
                job=job
            )

        return Response({
            "ranked": result["ranked_candidates"],
            "schedule": result["schedule"]
        })