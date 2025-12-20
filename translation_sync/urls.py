from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TranslationSyncViewSet, TranslationSyncLogViewSet

router = DefaultRouter()
router.register(r'sync', TranslationSyncViewSet, basename='translation-sync')
router.register(r'logs', TranslationSyncLogViewSet, basename='translation-sync-logs')

urlpatterns = [
    path('', include(router.urls)),
]
