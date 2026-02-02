from rest_framework import serializers


class ManageUserSerializer(serializers.Serializer):
    status = serializers.IntegerField()


class ManageBookSerializer(serializers.Serializer):
    title = serializers.CharField(required=False, allow_blank=True)
    price = serializers.DecimalField(max_digits=19, decimal_places=0, required=False)
    status = serializers.IntegerField(required=False)


class ManageOrderSerializer(serializers.Serializer):
    statusId = serializers.IntegerField()
