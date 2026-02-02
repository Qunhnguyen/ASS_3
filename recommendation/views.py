from rest_framework import views
from rest_framework.response import Response

from recommendation.serializers import RecommendationListSerializer
from recommendation.services import RecommendationService


class RecommendationView(views.APIView):
    def get(self, request):
        service = RecommendationService()
        rec_list = service.generateRecommendation(request.user)
        return Response(RecommendationListSerializer(rec_list).data)


class RecommendationAnalyzeView(views.APIView):
    def get(self, request):
        service = RecommendationService()
        return Response(service.analyzeBehavior(request.user))
