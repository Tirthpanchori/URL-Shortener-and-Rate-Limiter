from rest_framework import serializers
from .models import ClickEvent

class ClickEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClickEvent
        fields = ['id', 'ip_address', 'user_agent', 'timestamp']
