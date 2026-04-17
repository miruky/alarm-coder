# Alarm Coder

コーディング問題を解くまで目覚ましが止まらない強制起床エージェント。

## 構成

- `alarm_loop.py` - アラーム音ループ（Claude Code タスクがバックグラウンド起動する）
- `alarm_coder/` - スタンドアロン版パッケージ
  - `main.py` - エントリポイント。問題表示、解答入力、テスト、タイマーを管理
  - `generator.py` - Anthropic API で問題生成。API キーがなければ組み込み問題を使用
  - `alarm.py` - macOS の afplay / say を使ったアラーム音管理
  - `judge.py` - subprocess で解答をサンドボックス実行してテスト
- `scheduled-task/SKILL.md` - Claude Code Desktop スケジュールタスクのプロンプト

## 実行

```bash
python -m alarm_coder          # 通常起動
python -m alarm_coder --quiet  # アラーム音なし
```
