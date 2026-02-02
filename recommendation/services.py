import time
from recommendation.models import RecommendationEngine, RecommendationList, RecommendationItem, UserBehaviorEvent


class RecommendationService:
    def analyzeBehavior(self, user):
        events = UserBehaviorEvent.objects.filter(user=user).count()
        return {'eventCount': events}

    def generateRecommendation(self, user):
        engine = RecommendationEngine.objects.first()
        if not engine:
            engine = RecommendationEngine.objects.create(name='default', version='1.0', config_json=None)
        rec_list = RecommendationList.objects.create(
            user=user,
            recommendation_engine=engine,
            generated_at=int(time.time()),
            strategy='simple',
        )
        RecommendationItem.objects.create(recommendation_list=rec_list, score=1, reason='popular')
        return rec_list
