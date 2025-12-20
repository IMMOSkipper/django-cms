from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from cms.models import Page
from parler.utils.context import switch_language
from .models import TranslationSyncLog
from .serializers import PageTranslationSerializer, TranslationSyncLogSerializer, TranslationSyncRequestSerializer

class TranslationSyncViewSet(viewsets.ViewSet):
    """ViewSet for translation synchronization operations"""

    @action(detail=False, methods=['get'])
    def page_status(self, request):
        """Get translation status for all pages"""
        pages = Page.objects.all()
        status_data = []
        
        for page in pages:
            translations = page.get_available_languages()
            page_info = {
                'id': page.id,
                'title': page.get_title(),
                'languages': translations,
                'translations': {}
            }
            
            for lang in translations:
                with switch_language(page, lang):
                    page_info['translations'][lang] = {
                        'title': page.get_title(),
                        'slug': page.slug,
                        'menu_title': page.menu_title,
                        'page_title': page.page_title,
                        'meta_description': page.meta_description
                    }
            
            status_data.append(page_info)
        
        return Response(status_data)

    @action(detail=False, methods=['post'])
    def sync(self, request):
        """Sync translations between languages"""
        serializer = TranslationSyncRequestSerializer(data=request.data)
        
        if serializer.is_valid():
            page_ids = serializer.validated_data['page_ids']
            source_language = serializer.validated_data['source_language']
            target_languages = serializer.validated_data['target_languages']
            fields = serializer.validated_data.get('fields', ['title', 'slug', 'menu_title', 'page_title', 'meta_description'])
            
            results = []
            
            for page_id in page_ids:
                try:
                    page = Page.objects.get(id=page_id)
                    
                    # Check if source language is available
                    if source_language not in page.get_available_languages():
                        results.append({
                            'page_id': page_id,
                            'success': False,
                            'error': f"Source language {source_language} not available"
                        })
                        continue
                    
                    # Get source translations
                    with switch_language(page, source_language):
                        source_data = {}
                        for field in fields:
                            if hasattr(page, field):
                                source_data[field] = getattr(page, field)
                    
                    # Sync to target languages
                    for target_lang in target_languages:
                        try:
                            # Create or update translation
                            with switch_language(page, target_lang):
                                for field, value in source_data.items():
                                    setattr(page, field, value)
                            page.save()
                            
                            # Log the synchronization
                            TranslationSyncLog.objects.create(
                                page=page,
                                source_language=source_language,
                                target_language=target_lang,
                                synchronized_fields=fields,
                                created_by=request.user.username if request.user.is_authenticated else 'anonymous',
                                success=True
                            )
                            
                            results.append({
                                'page_id': page_id,
                                'source_language': source_language,
                                'target_language': target_lang,
                                'success': True,
                                'synced_fields': fields
                            })
                            
                        except Exception as e:
                            TranslationSyncLog.objects.create(
                                page=page,
                                source_language=source_language,
                                target_language=target_lang,
                                synchronized_fields=fields,
                                created_by=request.user.username if request.user.is_authenticated else 'anonymous',
                                success=False,
                                error_message=str(e)
                            )
                            
                            results.append({
                                'page_id': page_id,
                                'source_language': source_language,
                                'target_language': target_lang,
                                'success': False,
                                'error': str(e)
                            })
                            
                except Page.DoesNotExist:
                    results.append({
                        'page_id': page_id,
                        'success': False,
                        'error': "Page not found"
                    })
            
            return Response(results, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def diff(self, request):
        """Get translation differences between source and target languages"""
        page_id = request.query_params.get('page_id')
        source_lang = request.query_params.get('source_lang')
        target_lang = request.query_params.get('target_lang')
        
        if not all([page_id, source_lang, target_lang]):
            return Response({'error': 'Missing required parameters'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            page = Page.objects.get(id=page_id)
            
            if source_lang not in page.get_available_languages() or target_lang not in page.get_available_languages():
                return Response({'error': 'Language not available for this page'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Get source and target data
            source_data = {}
            target_data = {}
            
            with switch_language(page, source_lang):
                fields = ['title', 'slug', 'menu_title', 'page_title', 'meta_description']
                for field in fields:
                    source_data[field] = getattr(page, field)
            
            with switch_language(page, target_lang):
                for field in fields:
                    target_data[field] = getattr(page, field)
            
            # Calculate differences
            diff = []
            for field in fields:
                if source_data[field] != target_data[field]:
                    diff.append({
                        'field': field,
                        'source': source_data[field],
                        'target': target_data[field],
                        'different': True
                    })
                else:
                    diff.append({
                        'field': field,
                        'source': source_data[field],
                        'target': target_data[field],
                        'different': False
                    })
            
            return Response({
                'page_id': page_id,
                'source_language': source_lang,
                'target_language': target_lang,
                'differences': diff
            })
            
        except Page.DoesNotExist:
            return Response({'error': 'Page not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class TranslationSyncLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for translation sync logs"""
    queryset = TranslationSyncLog.objects.all()
    serializer_class = TranslationSyncLogSerializer
    ordering = ['-created_at']
