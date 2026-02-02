from rest_framework import serializers
from recommendation.models import RecommendationList, RecommendationItem


class RecommendationItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecommendationItem
        fields = ['id', 'score', 'reason']


class RecommendationListSerializer(serializers.ModelSerializer):
    items = RecommendationItemSerializer(many=True, read_only=True)

    class Meta:
        model = RecommendationList
        fields = ['id', 'generated_at', 'strategy', 'items']
