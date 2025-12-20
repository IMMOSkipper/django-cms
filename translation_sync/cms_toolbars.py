from cms.toolbar_base import CMSToolbar
from cms.toolbar_pool import toolbar_pool
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

@toolbar_pool.register
class TranslationSyncToolbar(CMSToolbar):
    """Add translation sync menu to Django-CMS toolbar"""
    def populate(self):
        # Add a new menu item to the toolbar
        menu = self.toolbar.get_or_create_menu('translation_sync', _('Translation Sync'))
        
        # Add link to translation sync management panel
        menu.add_link_item(
            _('Management Panel'),
            url=reverse('translation_sync_management'),
            position=1
        )
        
        # Add link to sync logs
        menu.add_link_item(
            _('Sync History'),
            url=reverse('admin:translation_sync_translationsynclog_changelist'),
            position=2
        )
