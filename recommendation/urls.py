from django.urls import path
from recommendation import views

urlpatterns = [
    path('recommendations', views.RecommendationView.as_view()),
    path('recommendations/analyze', views.RecommendationAnalyzeView.as_view()),
]
