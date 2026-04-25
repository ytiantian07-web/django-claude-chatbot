"""初期マイグレーション。

通常は `python manage.py makemigrations` で自動生成されるが、
リポジトリ単体で完結するよう手書きで同梱しています。
"""
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Conversation",
            fields=[
                ("id", models.BigAutoField(primary_key=True, serialize=False, auto_created=True, verbose_name="ID")),
                ("title", models.CharField(default="新しい会話", max_length=120, verbose_name="タイトル")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="作成日時")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="更新日時")),
            ],
            options={
                "verbose_name": "会話",
                "verbose_name_plural": "会話",
                "ordering": ["-updated_at"],
            },
        ),
        migrations.CreateModel(
            name="Message",
            fields=[
                ("id", models.BigAutoField(primary_key=True, serialize=False, auto_created=True, verbose_name="ID")),
                ("role", models.CharField(choices=[("user", "ユーザー"), ("assistant", "アシスタント")], max_length=16, verbose_name="役割")),
                ("content", models.TextField(verbose_name="本文")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="作成日時")),
                ("conversation", models.ForeignKey(
                    on_delete=models.deletion.CASCADE,
                    related_name="messages",
                    to="chat.conversation",
                    verbose_name="会話",
                )),
            ],
            options={
                "verbose_name": "メッセージ",
                "verbose_name_plural": "メッセージ",
                "ordering": ["created_at"],
            },
        ),
    ]
