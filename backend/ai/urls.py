from django.urls import path

from ai.views import (
    HRChatbotView,
    InterviewQuestionsView,
    JobMatchView,
    ResumeImproveView,
    SemanticSearchView,
)

urlpatterns = [
    path('interview/questions', InterviewQuestionsView.as_view(), name='interview-questions'),
    path('resume/improve', ResumeImproveView.as_view(), name='resume-improve'),
    path('job/match', JobMatchView.as_view(), name='job-match'),
    path('search/semantic', SemanticSearchView.as_view(), name='semantic-search'),
    path('chatbot', HRChatbotView.as_view(), name='hr-chatbot'),
]
