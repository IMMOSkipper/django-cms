# Translation Sync Management Panel

A Django CMS plugin for managing multilingual content synchronization with a Vue 3 frontend.

## Features

1. **Translation Status Display**: Shows all pages and their current translation status
2. **One-Click Copy**: Copy content from source language to target language
3. **Field Diff Comparison**: Visual comparison of translation differences
4. **Batch Sync**: Synchronize translations for multiple pages at once

## Installation

### 1. Add to INSTALLED_APPS

Add `'translation_sync'` to your Django project's `INSTALLED_APPS` setting:

```python
# settings.py
INSTALLED_APPS = [
    # ... other apps
    'translation_sync',
]
```

### 2. Include URLs

Add the translation_sync URLs to your project's `urls.py`:

```python
# urls.py
from django.urls import path, include

urlpatterns = [
    # ... other urls
    path('translation-sync/', include('translation_sync.urls')),
]
```

### 3. Collect Static Files

Run the collectstatic command:

```bash
python manage.py collectstatic
```

## Usage

1. Navigate to `/translation-sync/` in your Django admin
2. Select the source and target languages from the dropdowns
3. View the translation status of all pages
4. Use the buttons to:
   - Copy translation for individual pages
   - Show field differences
   - Select multiple pages for batch synchronization

## API Endpoints

### Get Translation Status

```
GET /translation-sync/api/translations/
```

Returns all pages with their translation status.

### Copy Translation

```
POST /translation-sync/api/translations/{page_id}/copy_translation/
Content-Type: application/json

{
  "source_language": "en",
  "target_language": "fr"
}
```

Copies translation from source to target language for a specific page.

### Batch Sync

```
POST /translation-sync/api/translations/batch_sync/
Content-Type: application/json

{
  "page_ids": [1, 2, 3],
  "source_language": "en",
  "target_language": "fr"
}
```

Synchronizes translations for multiple pages.

### Translation Diff

```
GET /translation-sync/api/translations/{page_id}/translation_diff/?source_language=en&target_language=fr
```

Returns field differences between source and target languages.
