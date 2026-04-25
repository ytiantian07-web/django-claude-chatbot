"""chat アプリのテスト。

実行方法：
    python manage.py test chat

外部API（Anthropic）への通信は `unittest.mock.patch` でモック化し、
テストが外部依存・APIキー有無で失敗しないようにしている。
"""
from unittest.mock import patch, MagicMock

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Conversation, Message

User = get_user_model()


# ============================================
# モデル層のテスト
# ============================================
class ConversationModelTests(TestCase):
    """Conversation モデルの基本動作確認。"""

    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="pass1234")

    def test_default_title(self):
        """タイトル未指定時にデフォルト値が入ること。"""
        c = Conversation.objects.create(user=self.user)
        self.assertEqual(c.title, "新しい会話")

    def test_str_representation(self):
        """__str__ が "title(pk)" 形式で返ること。"""
        c = Conversation.objects.create(user=self.user, title="天気の話")
        self.assertEqual(str(c), f"天気の話({c.pk})")

    def test_ordering_by_updated_at_desc(self):
        """新しい更新ほど先頭に来ること（Meta.ordering）。"""
        old = Conversation.objects.create(user=self.user, title="古い")
        new = Conversation.objects.create(user=self.user, title="新しい")
        result = list(Conversation.objects.all())
        self.assertEqual(result[0], new)
        self.assertEqual(result[1], old)

    def test_user_cascade_delete(self):
        """ユーザー削除時に紐づく会話も削除されること。"""
        Conversation.objects.create(user=self.user, title="削除予定")
        self.user.delete()
        self.assertEqual(Conversation.objects.count(), 0)


class MessageModelTests(TestCase):
    """Message モデルの基本動作確認。"""

    def setUp(self):
        self.user = User.objects.create_user(username="bob", password="pass1234")
        self.conversation = Conversation.objects.create(user=self.user)

    def test_message_str(self):
        """__str__ が役割と本文先頭30字を返すこと。"""
        m = Message.objects.create(
            conversation=self.conversation, role="user", content="こんにちは" * 10,
        )
        self.assertTrue(str(m).startswith("[user]"))

    def test_messages_ordered_by_created_at(self):
        """メッセージが作成日時順に並ぶこと（会話として読めるように）。"""
        m1 = Message.objects.create(conversation=self.conversation, role="user", content="1")
        m2 = Message.objects.create(conversation=self.conversation, role="assistant", content="2")
        m3 = Message.objects.create(conversation=self.conversation, role="user", content="3")
        result = list(self.conversation.messages.all())
        self.assertEqual(result, [m1, m2, m3])

    def test_conversation_cascade_delete(self):
        """会話削除時に紐づくメッセージも削除されること。"""
        Message.objects.create(conversation=self.conversation, role="user", content="x")
        self.conversation.delete()
        self.assertEqual(Message.objects.count(), 0)


# ============================================
# ビュー層のテスト
# ============================================
class AuthRequiredTests(TestCase):
    """未ログイン時にログインページへリダイレクトされることを確認。"""

    def test_index_requires_login(self):
        response = self.client.get(reverse("chat:index"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_create_requires_login(self):
        response = self.client.post(reverse("chat:create"))
        self.assertEqual(response.status_code, 302)


class IndexViewTests(TestCase):
    """会話一覧ページの動作確認。"""

    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="pw")
        self.bob = User.objects.create_user(username="bob", password="pw")
        Conversation.objects.create(user=self.alice, title="アリスの会話")
        Conversation.objects.create(user=self.bob, title="ボブの会話")

    def test_only_own_conversations_visible(self):
        """自分の会話だけが一覧に表示されること（他ユーザーのは非表示）。"""
        self.client.login(username="alice", password="pw")
        response = self.client.get(reverse("chat:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "アリスの会話")
        self.assertNotContains(response, "ボブの会話")


class CreateConversationViewTests(TestCase):
    """会話作成ビューの動作確認。"""

    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="pw")
        self.client.login(username="alice", password="pw")

    def test_post_creates_conversation_owned_by_user(self):
        """POST すると自分が所有する会話が作られること。"""
        response = self.client.post(reverse("chat:create"))
        self.assertEqual(Conversation.objects.count(), 1)
        c = Conversation.objects.first()
        self.assertEqual(c.user, self.user)
        self.assertRedirects(response, reverse("chat:detail", args=[c.pk]))

    def test_get_not_allowed(self):
        """GET では拒否されること（CSRF 対策のため POST 限定）。"""
        response = self.client.get(reverse("chat:create"))
        self.assertEqual(response.status_code, 405)


class ConversationDetailViewTests(TestCase):
    """会話詳細ビューの動作確認（IDORテスト含む）。"""

    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="pw")
        self.bob = User.objects.create_user(username="bob", password="pw")
        self.alice_convo = Conversation.objects.create(user=self.alice, title="A")
        self.bob_convo = Conversation.objects.create(user=self.bob, title="B")

    def test_owner_can_view(self):
        self.client.login(username="alice", password="pw")
        response = self.client.get(reverse("chat:detail", args=[self.alice_convo.pk]))
        self.assertEqual(response.status_code, 200)

    def test_other_user_gets_404(self):
        """他ユーザーの会話への直アクセスは 404（IDOR 対策の確認）。"""
        self.client.login(username="alice", password="pw")
        response = self.client.get(reverse("chat:detail", args=[self.bob_convo.pk]))
        self.assertEqual(response.status_code, 404)

    @patch("chat.views._get_anthropic_client")
    def test_post_message_calls_claude_api(self, mock_get_client):
        """メッセージ送信で Claude API が呼ばれ、応答が保存されること。"""
        # モック応答を組み立てる
        mock_text_block = MagicMock(type="text", text="こんにちは！")
        mock_response = MagicMock(content=[mock_text_block])
        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_response
        mock_get_client.return_value = mock_client

        self.client.login(username="alice", password="pw")
        response = self.client.post(
            reverse("chat:detail", args=[self.alice_convo.pk]),
            {"content": "こんにちは"},
        )
        self.assertEqual(response.status_code, 302)
        # ユーザー発言とアシスタント応答の2件が保存されている
        msgs = self.alice_convo.messages.order_by("created_at")
        self.assertEqual(msgs.count(), 2)
        self.assertEqual(msgs[0].role, "user")
        self.assertEqual(msgs[0].content, "こんにちは")
        self.assertEqual(msgs[1].role, "assistant")
        self.assertEqual(msgs[1].content, "こんにちは！")
        # API が想定通り呼ばれた
        mock_client.messages.create.assert_called_once()

    @patch("chat.views._get_anthropic_client")
    def test_first_message_becomes_title(self, mock_get_client):
        """最初のユーザー発言が会話タイトルに採用されること。"""
        mock_get_client.return_value.messages.create.return_value = MagicMock(
            content=[MagicMock(type="text", text="OK")]
        )
        self.client.login(username="alice", password="pw")
        self.client.post(
            reverse("chat:detail", args=[self.alice_convo.pk]),
            {"content": "今日の天気を教えて"},
        )
        self.alice_convo.refresh_from_db()
        self.assertEqual(self.alice_convo.title, "今日の天気を教えて")
