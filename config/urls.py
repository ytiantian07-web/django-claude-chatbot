"""プロジェクトルートのURL設定。

- /admin/             : Django Admin
- /accounts/login/    : Django 標準のログイン/ログアウト等
- /                   : chat アプリ
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    # Django 標準の認証関連URL（login, logout, password_change 等）
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("chat.urls")),
]
