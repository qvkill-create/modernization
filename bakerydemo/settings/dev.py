from .base import *  # noqa: F403, F401

DEBUG = True

# Django 6.1: EMAIL_BACKEND → MAILERS (같은 콘솔 백엔드)
MAILERS = {'default': {'BACKEND': 'django.core.mail.backends.console.EmailBackend'}}

# BASE_URL required for notification emails
BASE_URL = 'http://localhost:8000'
WAGTAILADMIN_BASE_URL = BASE_URL  # Wagtail 3.0에서 BASE_URL의 새 이름

ALLOWED_HOSTS = ['*']
