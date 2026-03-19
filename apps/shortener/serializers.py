from rest_framework import serializers
from .models import ShortenedURL

class ShortenedURLSerializer(serializers.ModelSerializer):
    short_url = serializers.ReadOnlyField()

    class Meta:
        model = ShortenedURL
        fields = [
            'id', 'original_url', 'short_code', 'custom_slug', 
            'short_url', 'created_at', 'expires_at', 'is_active'
        ]
        read_only_fields = ['short_code', 'is_active']
        
    def validate_custom_slug(self, value):
        if value and ShortenedURL.objects.filter(short_code=value).exists():
            raise serializers.ValidationError("This slug is already in use.")
        return value
        
    def create(self, validated_data):
        user = self.context['request'].user
        if user and user.is_authenticated:
            validated_data['created_by'] = user
            
        custom_slug = validated_data.get('custom_slug')
        if custom_slug:
            validated_data['short_code'] = custom_slug
            
        return super().create(validated_data)
