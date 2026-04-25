"""ビュー（コントローラ層）。

関数ベースビュー（FBV）で実装。`@login_required` でログイン必須化し、
ユーザーごとに会話履歴を分離している。
"""
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods

from anthropic import Anthropic, APIError

from .forms import MessageForm
from .models import Conversation, Message


def _get_anthropic_client() -> Anthropic:
    """Anthropic クライアントを生成して返す。

    本番ではコネクションプールやリトライ設定なども検討する。
    """
    return Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def _build_history_for_api(conversation: Conversation) -> list[dict]:
    """Claude API に渡す履歴形式 [{role, content}] に変換する。"""
    return [
        {"role": msg.role, "content": msg.content}
        for msg in conversation.messages.all()
    ]


@login_required
def index(request):
    """トップページ：ログインユーザー自身の会話一覧を表示。

    `select_related` でユーザー情報を、`prefetch_related` でメッセージを
    まとめて取得し、N+1 クエリを回避している。
    """
    conversations = (
        Conversation.objects
        .filter(user=request.user)
        .prefetch_related("messages")[:20]
    )
    return render(request, "chat/index.html", {"conversations": conversations})


@login_required
@require_http_methods(["POST"])
def create_conversation(request):
    """新しい会話を作成し、その詳細画面にリダイレクトする。"""
    conversation = Conversation.objects.create(
        user=request.user,
        title="新しい会話",
    )
    return redirect("chat:detail", pk=conversation.pk)


@login_required
def conversation_detail(request, pk: int):
    """会話詳細：履歴の表示とメッセージ送信を行う。

    `get_object_or_404` に user フィルタを噛ませることで、他ユーザーの
    会話への直アクセスを 404 で弾く（IDOR 対策）。
    """
    conversation = get_object_or_404(Conversation, pk=pk, user=request.user)

    if request.method == "POST":
        form = MessageForm(request.POST)
        if form.is_valid():
            # 1. ユーザーの発言を保存
            user_msg = form.save(commit=False)
            user_msg.conversation = conversation
            user_msg.role = "user"
            user_msg.save()

            # 2. Claude API を呼び出して応答を取得
            try:
                client = _get_anthropic_client()
                response = client.messages.create(
                    model=settings.ANTHROPIC_MODEL,
                    max_tokens=1024,
                    system=(
                        "あなたは親しみやすく丁寧な日本語で答えるアシスタントです。"
                        "回答は簡潔に、必要に応じて箇条書きを使ってください。"
                    ),
                    messages=_build_history_for_api(conversation),
                )
                assistant_text = "".join(
                    block.text for block in response.content if block.type == "text"
                )
            except APIError as e:
                # API エラー時はメッセージとしてそのまま表示
                assistant_text = f"[APIエラー] {e}"
                messages.error(request, "Claude API の呼び出しに失敗しました。")

            # 3. アシスタントの応答を保存
            Message.objects.create(
                conversation=conversation,
                role="assistant",
                content=assistant_text,
            )

            # 4. 最初のユーザー発言をタイトルとして採用（短縮）
            if conversation.messages.filter(role="user").count() == 1:
                conversation.title = user_msg.content[:30]
                conversation.save(update_fields=["title", "updated_at"])

            return redirect("chat:detail", pk=conversation.pk)
    else:
        form = MessageForm()

    return render(request, "chat/conversation_detail.html", {
        "conversation": conversation,
        "messages_list": conversation.messages.all(),
        "form": form,
    })
