"""フォーム定義。"""
from django import forms
from .models import Message


class MessageForm(forms.ModelForm):
    """ユーザーがメッセージを送るためのフォーム。"""

    class Meta:
        model = Message
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "メッセージを入力（Shift+Enterで改行）",
                "class": "message-input",
            }),
        }
        labels = {"content": ""}
