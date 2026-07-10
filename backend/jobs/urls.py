from django.urls import path

from jobs.views import JobArchiveView, JobDetailView, JobListCreateView

urlpatterns = [
    path('', JobListCreateView.as_view(), name='job-list'),
    path('<str:job_id>', JobDetailView.as_view(), name='job-detail'),
    path('<str:job_id>/archive', JobArchiveView.as_view(), name='job-archive'),
]
