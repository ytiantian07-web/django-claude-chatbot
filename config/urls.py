"""プロジェクトルートのURL設定。

`/admin/` を Django Admin に、それ以外を `chat` アプリに振り分けています。
アプリのURL定義は `chat/urls.py` に分離する慣例（include パターン）。
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("chat.urls")),
]
