from rest_framework import serializers
from cms.models import Page, PageContent, PageUrl
from django.contrib.sites.models import Site


class PageUrlSerializer(serializers.ModelSerializer):
    class Meta:
        model = PageUrl
        fields = ['language', 'slug', 'path']


class PageContentSerializer(serializers.ModelSerializer):
    page_url = serializers.SerializerMethodField()

    class Meta:
        model = PageContent
        fields = [
            'language', 'title', 'menu_title', 'page_title',
            'slug', 'meta_description', 'page_url'
        ]

    def get_page_url(self, obj):
        try:
            page_url = PageUrl.objects.get(page=obj.page, language=obj.language)
            return PageUrlSerializer(page_url).data
        except PageUrl.DoesNotExist:
            return None


class PageTranslationStatusSerializer(serializers.ModelSerializer):
    translations = serializers.SerializerMethodField()
    available_languages = serializers.SerializerMethodField()
    missing_translations = serializers.SerializerMethodField()

    class Meta:
        model = Page
        fields = [
            'id', 'site', 'translations', 'available_languages',
            'missing_translations'
        ]

    def get_translations(self, obj):
        contents = PageContent.objects.filter(page=obj)
        return PageContentSerializer(contents, many=True).data

    def get_available_languages(self, obj):
        from cms.utils.i18n import get_language_list
        return get_language_list(site_id=obj.site_id)

    def get_missing_translations(self, obj):
        from cms.utils.i18n import get_language_list
        available_langs = set(get_language_list(site_id=obj.site_id))
        existing_langs = set(content.language for content in PageContent.objects.filter(page=obj))
        return list(available_langs - existing_langs)
