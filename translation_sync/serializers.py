from rest_framework import serializers
from cms.models import Page
from parler.models import TranslatableModel
from .models import TranslationSyncLog

class PageTranslationSerializer(serializers.ModelSerializer):
    """Serializer for Page translation data"""
    class Meta:
        model = Page
        fields = ['id', 'title', 'slug', 'menu_title', 'page_title', 'meta_description']

class TranslationSyncLogSerializer(serializers.ModelSerializer):
    """Serializer for translation sync logs"""
    class Meta:
        model = TranslationSyncLog
        fields = ['id', 'page', 'source_language', 'target_language', 'synchronized_fields', 
                  'created_at', 'created_by', 'success', 'error_message']
        read_only_fields = ['created_at', 'success', 'error_message']

class TranslationSyncRequestSerializer(serializers.Serializer):
    """Serializer for translation sync requests"""
    page_ids = serializers.ListField(child=serializers.IntegerField())
    source_language = serializers.CharField(max_length=10)
    target_languages = serializers.ListField(child=serializers.CharField(max_length=10))
    fields = serializers.ListField(child=serializers.CharField(), required=False)
