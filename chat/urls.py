"""chat アプリ内のURL定義。

`app_name` を設定することで、テンプレートから `{% url 'chat:detail' pk=... %}`
のように名前空間付きで参照できる。
"""
from django.urls import path
from . import views

app_name = "chat"

urlpatterns = [
    path("", views.index, name="index"),
    path("conversations/new/", views.create_conversation, name="create"),
    path("conversations/<int:pk>/", views.conversation_detail, name="detail"),
]
