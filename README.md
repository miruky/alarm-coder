# Alarm Coder

コーディング問題を解くまで目覚ましが止まらない、強制起床AIエージェント。

## 特徴

- **机に向かう必要がある**: 問題はターミナルに表示され、コードで解答する必要があるため、スマホでは解けない
- **毎回ランダムな問題**: Claude（API or Claude Code）がその場で問題を生成するため、同じ問題は出ない
- **10分タイムアウト**: 10分以内に解けなかった場合、自動的に模範解答と解説が表示される
- **教育的価値**: アルゴリズム、データ構造、文字列操作など実践的な問題を出題

## セットアップ

### 方法 1: Claude Code Desktop のスケジュール機能（推奨）

1. リポジトリをクローン:
```bash
git clone https://github.com/miruky/alarm-coder.git ~/alarm-coder
```

2. Claude Code Desktop でスケジュールタスクを作成:
   - Claude Code Desktop を開く
   - 左サイドバーの「Schedule」をクリック
   - 「New task」→「New local task」を選択
   - `scheduled-task/SKILL.md` の内容をプロンプトに貼り付け
   - スケジュールを「Every day at 7:00 AM」に設定

### 方法 2: スタンドアロン（Claude Code なしで使用）

1. 依存関係のインストール:
```bash
cd ~/alarm-coder
pip install -r requirements.txt
```

2. Anthropic API キーを設定（オプション、なくても組み込み問題で動作）:
```bash
export ANTHROPIC_API_KEY="your-api-key"
```

3. 実行:
```bash
python -m alarm_coder
```

4. crontab で毎朝 7 時に実行:
```bash
crontab -e
# 以下を追加:
0 7 * * * cd ~/alarm-coder && /usr/bin/python3 -m alarm_coder
```

## オプション

```
--quiet     アラーム音を鳴らさない（テスト用）
--timeout   制限時間を秒数で指定（デフォルト: 600）
```

## 動作環境

- macOS（`afplay`、`say` コマンドを使用）
- Python 3.10+
- Claude Code Desktop（スケジュール機能を使う場合）

## プロジェクト構成

```
alarm-coder/
├── alarm_loop.py              # アラーム音ループ（Claude Code タスク用）
├── alarm_coder/
│   ├── main.py                # スタンドアロン版メインロジック
│   ├── generator.py           # 問題生成（API + 組み込みフォールバック）
│   ├── alarm.py               # アラーム音管理
│   └── judge.py               # 解答テスト実行
├── scheduled-task/
│   └── SKILL.md               # Claude Code Desktop タスクプロンプト
├── requirements.txt
└── CLAUDE.md
```

## ライセンス

MIT
