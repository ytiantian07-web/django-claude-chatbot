"""WSGI 用エントリポイント（本番デプロイ時に gunicorn などから参照される）。"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
application = get_wsgi_application()
