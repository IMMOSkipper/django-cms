from django.utils.translation import gettext_lazy as _
from django.urls import reverse

from cms.toolbar_base import CMSToolbar
from cms.toolbar_pool import toolbar_pool
from cms.toolbar.items import SubMenu
from cms.utils.urlutils import admin_reverse


@toolbar_pool.register
class TranslationSyncToolbar(CMSToolbar):
    """Toolbar integration for translation sync management panel"""
    
    def populate(self):
        # Add a new menu item to the toolbar
        menu_title = _("Translation Sync")
        
        # Create a submenu for translation sync actions
        translation_menu = self.toolbar.get_or_create_menu(
            'translation-sync-menu',
            menu_title
        )
        
        # Add link to translation management panel
        translation_menu.add_link_item(
            _("Manage Translations"),
            url=reverse('translation_sync:translation_management'),
            active=self.request.resolver_match.url_name == 'translation_management'
        )
        
        # You can add more items here if needed in the future
        # translation_menu.add_link_item(
        #     _("Translation Settings"),
        #     url=admin_reverse('some_settings_url')
        # )
