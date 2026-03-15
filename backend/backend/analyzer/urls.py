from django.urls import path
from .views import upload_resume,  get_job_titles

urlpatterns = [
    path('upload/', upload_resume),
    path('job-titles/', get_job_titles),
]
