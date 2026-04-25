"""Conversation に所有ユーザー（FK）を追加するマイグレーション。

既存データ互換のため null=True で追加している。本番では別途データ移行スクリプト
で既存会話に管理者ユーザーを割り当てた上で NOT NULL 化するのが定石。
"""
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("chat", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="conversation",
            name="user",
            field=models.ForeignKey(
                null=True,
                blank=True,
                on_delete=models.deletion.CASCADE,
                related_name="conversations",
                to=settings.AUTH_USER_MODEL,
                verbose_name="所有ユーザー",
            ),
        ),
    ]
