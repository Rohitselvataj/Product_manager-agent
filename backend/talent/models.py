from djongo import models

class JobDescription(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)  # Link to PM user

class Candidate(models.Model):
    name = models.CharField(max_length=255)
    resume_text = models.TextField()  # Extracted text
    fit_score = models.FloatField(default=0.0)
    job = models.ForeignKey(JobDescription, on_delete=models.CASCADE)