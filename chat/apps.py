"""chat アプリの設定クラス。INSTALLED_APPS から参照される。"""
from django.apps import AppConfig


class ChatConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "chat"
    verbose_name = "チャット"
