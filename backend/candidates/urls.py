from django.urls import path

from candidates.views import (
    CandidateDetailView,
    CandidateListView,
    MatchView,
    ResumeUploadView,
)

urlpatterns = [
    path('resume/upload', ResumeUploadView.as_view(), name='resume-upload'),
    path('candidates', CandidateListView.as_view(), name='candidate-list'),
    path('candidate/<str:candidate_id>', CandidateDetailView.as_view(), name='candidate-detail'),
    path('match', MatchView.as_view(), name='match'),
]
