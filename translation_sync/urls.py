from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TranslationSyncViewSet, translation_management_panel

router = DefaultRouter()
router.register(r'translations', TranslationSyncViewSet, basename='translations')

app_name = 'translation_sync'

urlpatterns = [
    path('', translation_management_panel, name='translation_management'),
    path('api/', include(router.urls)),
]
