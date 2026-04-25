"""Django Admin への登録。

`/admin/` から会話・メッセージを閲覧・編集できるようになる。
"""
from django.contrib import admin
from .models import Conversation, Message


class MessageInline(admin.TabularInline):
    """会話の編集画面内にメッセージを一覧表示するためのインライン。"""
    model = Message
    extra = 0
    readonly_fields = ("role", "content", "created_at")
    can_delete = False


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "message_count", "created_at", "updated_at")
    search_fields = ("title",)
    inlines = [MessageInline]

    @admin.display(description="メッセージ数")
    def message_count(self, obj: Conversation) -> int:
        return obj.messages.count()


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("id", "conversation", "role", "short_content", "created_at")
    list_filter = ("role",)
    search_fields = ("content",)

    @admin.display(description="本文（先頭40字）")
    def short_content(self, obj: Message) -> str:
        return obj.content[:40] + ("…" if len(obj.content) > 40 else "")
