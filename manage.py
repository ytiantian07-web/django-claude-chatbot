#!/usr/bin/env python
"""Django のコマンドラインユーティリティ。

`python manage.py runserver` などのコマンドを叩くためのエントリポイントです。
Django プロジェクトではこのファイルを直接編集することはほぼありません。
"""
import os
import sys


def main():
    """管理コマンドを実行する。"""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Django をインポートできませんでした。仮想環境が有効になっているか、"
            "`pip install -r requirements.txt` 済みかを確認してください。"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
