from django.db import models


class RecommendationEngine(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)
    version = models.CharField(db_column='Version', max_length=255, null=True, blank=True)
    config_json = models.IntegerField(db_column='ConfigJson', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'recommendationengine'


class RecommendationList(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='recommendation_lists')
    recommendation_engine = models.ForeignKey('recommendation.RecommendationEngine', db_column='RecommendationEngineID', on_delete=models.DO_NOTHING, related_name='recommendation_lists')
    generated_at = models.IntegerField(db_column='GeneratedAt', null=True, blank=True)
    strategy = models.CharField(db_column='Strategy', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'recommendationlist'


class RecommendationItem(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    recommendation_list = models.ForeignKey('recommendation.RecommendationList', db_column='RecommendationListID', on_delete=models.DO_NOTHING, related_name='items')
    score = models.DecimalField(db_column='Score', max_digits=19, decimal_places=0, null=True, blank=True)
    reason = models.CharField(db_column='Reason', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'recommendationitem'


class UserBehaviorEvent(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    book = models.ForeignKey('catalog.Book', db_column='BookID', on_delete=models.DO_NOTHING, related_name='behavior_events')
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='behavior_events')
    event_type = models.IntegerField(db_column='EventType', null=True, blank=True)
    metadata_json = models.IntegerField(db_column='MetadataJson', null=True, blank=True)
    created_at = models.IntegerField(db_column='CreatedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'userbehaviorevent'
