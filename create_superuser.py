#!/usr/bin/env python
import os
import sys

# 设置 Django 环境
PROJECT_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "cms", "test_utils"))
sys.path.insert(0, PROJECT_PATH)

# 配置 Django 设置
from django.conf import settings
settings.configure(
    SECRET_KEY='Welcome to django CMS',
    DATABASES={
        'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': os.path.join(os.path.dirname(__file__), 'local.sqlite')}
    },
    INSTALLED_APPS=[
        'django.contrib.auth',
        'django.contrib.contenttypes',
        'django.contrib.sessions',
        'djangocms_admin_style',
        'django.contrib.admin',
        'django.contrib.sites',
        'django.contrib.staticfiles',
        'django.contrib.messages',
        'treebeard',
        'cms',
        'menus',
        'sekizai',
    ],
    MIGRATION_MODULES={
        'auth': None,
        'admin': None,
        'contenttypes': None,
        'sessions': None,
        'sites': None,
        'cms': None,
        'menus': None,
    },
    SITE_ID=1,
    TEMPLATES=[
        {
            'NAME': 'django',
            'BACKEND': 'django.template.backends.django.DjangoTemplates',
            'DIRS': [],
            'OPTIONS': {
                'context_processors': [
                    'django.contrib.auth.context_processors.auth',
                    'django.contrib.messages.context_processors.messages',
                    'django.template.context_processors.i18n',
                    'django.template.context_processors.debug',
                    'django.template.context_processors.request',
                    'django.template.context_processors.media',
                    'django.template.context_processors.csrf',
                    'cms.context_processors.cms_settings',
                    'sekizai.context_processors.sekizai',
                    'django.template.context_processors.static',
                ],
            },
        }
    ],
    MIDDLEWARE=[
        'django.middleware.cache.UpdateCacheMiddleware',
        'django.middleware.http.ConditionalGetMiddleware',
        'django.contrib.sessions.middleware.SessionMiddleware',
        'django.contrib.auth.middleware.AuthenticationMiddleware',
        'django.contrib.messages.middleware.MessageMiddleware',
        'django.middleware.csrf.CsrfViewMiddleware',
        'django.middleware.locale.LocaleMiddleware',
        'django.middleware.common.CommonMiddleware',
        'cms.middleware.language.LanguageCookieMiddleware',
        'cms.middleware.user.CurrentUserMiddleware',
        'cms.middleware.page.CurrentPageMiddleware',
        'cms.middleware.toolbar.ToolbarMiddleware',
        'django.middleware.cache.FetchFromCacheMiddleware',
    ],
    CMS_CONFIRM_VERSION4=True,
)

# 初始化 Django
import django
django.setup()

# 运行数据库同步
from django.core.management import call_command
print('正在创建数据库表...')
call_command('migrate', '--run-syncdb', '--noinput')

# 创建超级用户
from django.contrib.auth import get_user_model
User = get_user_model()

if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@admin.com', 'admin')
    print('超级用户 admin 已创建，用户名: admin，密码: admin')
else:
    print('超级用户 admin 已存在，用户名: admin，密码: admin')
