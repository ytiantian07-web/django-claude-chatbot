# Django × Claude API チャットボット

Django で構築した、Anthropic Claude API を使ったシンプルなチャットボット Web アプリです。
Django の基本構成（Model / View / Template / Admin / URL routing / Form / Migration）を一通り押さえています。

## 主な機能

- 💬 Claude API（claude-sonnet-4-5）と対話できるチャット画面
- 🔐 ログイン認証（Django 標準 auth）／ユーザーごとに会話履歴を分離
- 🛡 IDOR 対策（他ユーザーの会話への直アクセスは 404）
- 🗂 会話セッションを保存・Admin から閲覧管理可能
- 🔑 環境変数で API キーを安全に管理（`python-decouple`）
- ✅ ユニットテスト 16 ケース（モデル・ビュー・認証・API モック含む）

## 技術スタック

| 分類 | 採用技術 |
|---|---|
| 言語 | Python 3.11+ |
| Web フレームワーク | Django 5.x |
| LLM | Anthropic Claude API（`anthropic` 公式 SDK） |
| DB | SQLite（開発用、PostgreSQL に差し替え可能） |
| 設定管理 | python-decouple |

## ディレクトリ構成

```
django-claude-chatbot/
├── README.md
├── .env.example          # 環境変数のテンプレート
├── .gitignore
├── requirements.txt
├── manage.py             # Django のエントリポイント
├── config/               # プロジェクト設定
│   ├── settings.py       # 各種設定（DB, INSTALLED_APPS, etc.）
│   ├── urls.py           # ルートURL設定
│   ├── wsgi.py           # 本番用 WSGI エントリ
│   └── asgi.py           # 非同期エントリ
└── chat/                 # チャット機能のアプリ
    ├── apps.py
    ├── models.py         # Conversation / Message モデル
    ├── views.py          # ビューロジック（@login_required、Claude API 呼び出し）
    ├── urls.py           # アプリ内のURL定義
    ├── admin.py          # Django Admin への登録
    ├── forms.py          # メッセージ送信フォーム
    ├── tests.py          # ユニットテスト 16 ケース
    ├── migrations/       # DBスキーマのマイグレーション
    └── templates/
        ├── chat/
        │   ├── base.html
        │   ├── index.html               # 会話一覧
        │   └── conversation_detail.html # 会話画面
        └── registration/
            └── login.html               # ログイン画面
```

## セットアップ手順

### 1. リポジトリをクローン
```bash
git clone <このリポジトリのURL>
cd django-claude-chatbot
```

### 2. 仮想環境を作成して依存パッケージをインストール
```bash
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. 環境変数を設定
`.env.example` をコピーして `.env` を作成し、Claude API キーを記入：
```bash
cp .env.example .env
# エディタで .env を開き、ANTHROPIC_API_KEY を設定
```

### 4. データベースをマイグレーション
```bash
python manage.py migrate
```

### 5. （任意）管理画面用の管理者ユーザーを作成
```bash
python manage.py createsuperuser
```

### 6. 開発サーバーを起動
```bash
python manage.py runserver
```

ブラウザで `http://127.0.0.1:8000/` にアクセス。
管理画面は `http://127.0.0.1:8000/admin/` から。

## テスト実行

```bash
python manage.py test chat -v 2
```

外部 API 呼び出しは `unittest.mock.patch` でモック化しているため、
APIキーが無くても全テストが通ります（16ケース）。

## 学習者向けポイント解説

このリポジトリは **Django の基本骨格** を学ぶサンプルとしても読めるように構成しています。

| ファイル | 学べる内容 |
|---|---|
| `config/settings.py` | INSTALLED_APPS、DB設定、テンプレートディレクトリ、環境変数の読み込み方 |
| `config/urls.py` | プロジェクトルートのURL → アプリへの委譲（`include`）の使い方 |
| `chat/models.py` | Model定義、リレーション（ForeignKey）、`Meta` クラスでの並び順制御 |
| `chat/views.py` | 関数ベースビュー、フォーム処理、外部API呼び出し、リダイレクト |
| `chat/urls.py` | URLパターンと名前付きURL（`name=`）の使い方 |
| `chat/admin.py` | Django Admin への登録、`list_display` のカスタマイズ |
| `chat/forms.py` | `forms.ModelForm` の最小構成 |
| `chat/templates/chat/base.html` | テンプレート継承（`extends` / `block`）の基本 |

## ライセンス

MIT
