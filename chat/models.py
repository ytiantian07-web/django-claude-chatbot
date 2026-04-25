"""チャット機能で使うデータモデル。

- Conversation : 1つの会話セッション（所有ユーザー + タイトル + 作成日）
- Message     : 会話に紐づく個別の発言（user / assistant）
"""
from django.conf import settings
from django.db import models


class Conversation(models.Model):
    """1つの会話セッションを表すモデル。

    `user` を ForeignKey にすることで、ユーザーごとに会話履歴を分離する。
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="conversations",
        verbose_name="所有ユーザー",
        null=True, blank=True,  # 既存データ互換のため nullable
    )
    title = models.CharField("タイトル", max_length=120, default="新しい会話")
    created_at = models.DateTimeField("作成日時", auto_now_add=True)
    updated_at = models.DateTimeField("更新日時", auto_now=True)

    class Meta:
        verbose_name = "会話"
        verbose_name_plural = "会話"
        ordering = ["-updated_at"]  # 新しい会話を上に

    def __str__(self) -> str:
        return f"{self.title}({self.pk})"


class Message(models.Model):
    """会話内の1メッセージ。"""

    ROLE_CHOICES = [
        ("user", "ユーザー"),
        ("assistant", "アシスタント"),
    ]

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
        verbose_name="会話",
    )
    role = models.CharField("役割", max_length=16, choices=ROLE_CHOICES)
    content = models.TextField("本文")
    created_at = models.DateTimeField("作成日時", auto_now_add=True)

    class Meta:
        verbose_name = "メッセージ"
        verbose_name_plural = "メッセージ"
        ordering = ["created_at"]  # 古い順に並べて会話として読めるように

    def __str__(self) -> str:
        return f"[{self.role}] {self.content[:30]}"
