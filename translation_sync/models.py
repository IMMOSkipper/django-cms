from django.db import models
from cms.models import Page

class TranslationSyncLog(models.Model):
    """Translation synchronization log entries"""
    page = models.ForeignKey(Page, on_delete=models.CASCADE, related_name='translation_sync_logs')
    source_language = models.CharField(max_length=10)
    target_language = models.CharField(max_length=10)
    synchronized_fields = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.CharField(max_length=255, blank=True)
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Translation Sync Log'
        verbose_name_plural = 'Translation Sync Logs'

    def __str__(self):
        return f"Sync {self.page} from {self.source_language} to {self.target_language} at {self.created_at}"
