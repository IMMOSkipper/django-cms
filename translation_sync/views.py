from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from cms.models import Page, PageContent, PageUrl
from cms.utils import get_language_list
from cms.utils.page import get_available_slug
from django.contrib.auth import get_user_model
from django.shortcuts import render
from .serializers import PageTranslationStatusSerializer
import json

User = get_user_model()


def translation_management_panel(request):
    """Render the translation management panel"""
    return render(request, 'translation_sync/management_panel.html')


class TranslationSyncViewSet(viewsets.ViewSet):
    """API endpoint for translation synchronization management"""

    def list(self, request):
        """Get all pages with their translation status"""
        pages = Page.objects.all().select_related('site')
        serializer = PageTranslationStatusSerializer(pages, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        """Get translation status for a specific page"""
        try:
            page = Page.objects.get(pk=pk)
            serializer = PageTranslationStatusSerializer(page)
            return Response(serializer.data)
        except Page.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def copy_translation(self, request, pk=None):
        """Copy translation from source language to target language for a specific page"""
        try:
            page = Page.objects.get(pk=pk)
            source_lang = request.data.get('source_language')
            target_lang = request.data.get('target_language')

            if not source_lang or not target_lang:
                return Response(
                    {'error': 'Source and target languages are required'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Check if source translation exists
            if not page.has_translation(source_lang):
                return Response(
                    {'error': f'Source translation {source_lang} does not exist'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Get source content
            source_content = page.get_content_obj(source_lang)

            # Create or update target content
            if page.has_translation(target_lang):
                target_content = page.get_content_obj(target_lang)
            else:
                target_content = PageContent(page=page, language=target_lang)

            # Copy fields
            target_content.title = source_content.title
            target_content.menu_title = source_content.menu_title
            target_content.page_title = source_content.page_title
            target_content.meta_description = source_content.meta_description
            target_content.template = source_content.template
            target_content.save()

            # Create or update PageUrl
            if page.urls.filter(language=source_lang).exists():
                source_url = page.urls.get(language=source_lang)
                if page.urls.filter(language=target_lang).exists():
                    target_url = page.urls.get(language=target_lang)
                else:
                    target_url = PageUrl(page=page, language=target_lang)

                # Generate unique slug for target language
                target_url.slug = get_available_slug(page.site, source_url.slug, target_lang)
                
                # Update path
                if page.parent:
                    base = page.parent.get_path(target_lang)
                    target_url.path = f"{base}/{target_url.slug}" if base else target_url.slug
                else:
                    target_url.path = target_url.slug
                
                target_url.save()

            # Copy plugins
            for placeholder in source_content.get_placeholders():
                try:
                    target_placeholder = target_content.get_placeholders().get(slot=placeholder.slot)
                    from cms.api import copy_plugins_to_placeholder
                    plugins = placeholder.get_plugins_list(source_lang)
                    copy_plugins_to_placeholder(plugins, target_placeholder, language=target_lang)
                except Exception as e:
                    return Response(
                        {'error': f'Error copying plugins: {str(e)}'}, 
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR
                    )

            return Response({'success': True})
        except Page.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=False, methods=['post'])
    def batch_sync(self, request):
        """Batch sync translations for multiple pages"""
        try:
            page_ids = request.data.get('page_ids', [])
            source_lang = request.data.get('source_language')
            target_lang = request.data.get('target_language')

            if not page_ids or not source_lang or not target_lang:
                return Response(
                    {'error': 'Page IDs, source and target languages are required'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )

            results = []
            for page_id in page_ids:
                try:
                    page = Page.objects.get(pk=page_id)
                    # Copy translation (reuse existing logic)
                    source_content = page.get_content_obj(source_lang)
                    
                    if page.has_translation(target_lang):
                        target_content = page.get_content_obj(target_lang)
                    else:
                        target_content = PageContent(page=page, language=target_lang)

                    # Copy fields
                    target_content.title = source_content.title
                    target_content.menu_title = source_content.menu_title
                    target_content.page_title = source_content.page_title
                    target_content.meta_description = source_content.meta_description
                    target_content.template = source_content.template
                    target_content.save()

                    results.append({'page_id': page_id, 'success': True})
                except Exception as e:
                    results.append({'page_id': page_id, 'success': False, 'error': str(e)})

            return Response({'results': results})
        except Exception as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=['get'])
    def translation_diff(self, request, pk=None):
        """Get translation differences between source and target languages for a page"""
        try:
            page = Page.objects.get(pk=pk)
            source_lang = request.GET.get('source_language')
            target_lang = request.GET.get('target_language')

            if not source_lang or not target_lang:
                return Response(
                    {'error': 'Source and target languages are required'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )

            if not page.has_translation(source_lang):
                return Response(
                    {'error': f'Source translation {source_lang} does not exist'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )

            source_content = page.get_content_obj(source_lang)
            diff = {
                'source_language': source_lang,
                'target_language': target_lang,
                'fields': {}
            }

            if page.has_translation(target_lang):
                target_content = page.get_content_obj(target_lang)
                fields_to_compare = ['title', 'menu_title', 'page_title', 'meta_description']
                
                for field in fields_to_compare:
                    source_val = getattr(source_content, field, '') or ''
                    target_val = getattr(target_content, field, '') or ''
                    diff['fields'][field] = {
                        'source': source_val,
                        'target': target_val,
                        'different': source_val != target_val
                    }
            else:
                # Target translation doesn't exist
                fields_to_compare = ['title', 'menu_title', 'page_title', 'meta_description']
                for field in fields_to_compare:
                    source_val = getattr(source_content, field, '') or ''
                    diff['fields'][field] = {
                        'source': source_val,
                        'target': '',
                        'different': True
                    }

            return Response(diff)
        except Page.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
