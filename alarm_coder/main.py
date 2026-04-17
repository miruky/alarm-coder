#!/usr/bin/env python3
"""Alarm Coder メインロジック（スタンドアロン版）

Claude Code Desktop のスケジュールタスクを使わず、
単体で動作するコマンドラインツール。
"""

import os
import sys
import time
import argparse
import signal
from datetime import datetime
from pathlib import Path

from alarm_coder.generator import generate_problem
from alarm_coder.alarm import AlarmManager
from alarm_coder.judge import run_tests

TIMEOUT_SECONDS = 600  # 10分
HISTORY_DIR = Path.home() / ".alarm-coder" / "history"


def clear_screen():
    os.system("clear" if os.name != "nt" else "cls")


def print_header(remaining: int, attempt: int = 0):
    mins, secs = divmod(remaining, 60)
    w = 60
    print("=" * w)
    print("  ALARM CODER - 問題を解いて目覚ましを止めろ".center(w))
    print(f"  残り時間: {mins:02d}:{secs:02d}".center(w))
    if attempt > 0:
        print(f"  挑戦回数: {attempt}".center(w))
    print("=" * w)
    print()


def read_solution() -> str:
    """解答を複数行で読み取る（空行2連続で確定）"""
    print("解答を入力してください（関数全体を書いてください。空行2回で送信）:")
    print("-" * 40)

    lines = []
    empty_count = 0

    while True:
        try:
            prompt = "... " if lines else ">>> "
            line = input(prompt)
            if line.strip() == "":
                empty_count += 1
                if empty_count >= 2 and lines:
                    break
                if lines:
                    lines.append("")
            else:
                empty_count = 0
                lines.append(line)
        except (EOFError, KeyboardInterrupt):
            print()
            break

    return "\n".join(lines).rstrip()


def save_result(problem: dict, solution: str, elapsed: float, attempts: int):
    """結果を履歴として保存"""
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)

    today = datetime.now().strftime("%Y-%m-%d")
    result_file = HISTORY_DIR / f"{today}.txt"

    with open(result_file, "w", encoding="utf-8") as f:
        f.write(f"日付: {today}\n")
        f.write(f"問題: {problem['title']}\n")
        f.write(f"難易度: {problem['difficulty']}\n")
        f.write(f"所要時間: {int(elapsed)}秒\n")
        f.write(f"挑戦回数: {attempts}\n")
        f.write(f"\n--- 解答 ---\n{solution}\n")

    print(f"結果を {result_file} に保存しました")


def main():
    parser = argparse.ArgumentParser(description="Alarm Coder - 強制起床エージェント")
    parser.add_argument("--quiet", action="store_true", help="アラーム音なし（テスト用）")
    parser.add_argument(
        "--timeout",
        type=int,
        default=TIMEOUT_SECONDS,
        help="制限時間（秒）。デフォルト: 600",
    )
    args = parser.parse_args()

    # アラーム開始
    alarm = AlarmManager(quiet=args.quiet)
    alarm.start()

    # Ctrl+C でアラーム停止 & 終了
    def sigint_handler(signum, frame):
        alarm.stop()
        print("\n\n中断しました。")
        sys.exit(1)

    signal.signal(signal.SIGINT, sigint_handler)

    # 問題生成
    clear_screen()
    print("\n問題を生成中...\n")

    try:
        problem = generate_problem()
    except Exception as e:
        alarm.stop()
        print(f"問題の生成に失敗しました: {e}")
        sys.exit(1)

    start_time = time.time()
    attempt = 0

    while True:
        elapsed = time.time() - start_time
        remaining = int(args.timeout - elapsed)

        if remaining <= 0:
            alarm.stop()
            clear_screen()
            print()
            print("=" * 60)
            print("  タイムアウト！ 解説を表示します")
            print("=" * 60)
            print()
            print(problem["explanation"])
            print()
            print("明日こそ時間内に解きましょう！")
            break

        clear_screen()
        print_header(remaining, attempt)

        # 問題表示
        print(f"【{problem['title']}】  難易度: {problem['difficulty']}")
        print()
        print(problem["description"])
        print()

        # 解答入力
        solution = read_solution()

        if not solution.strip():
            continue

        # テスト実行
        print("\nテスト実行中...")
        result = run_tests(solution, problem["function_name"], problem["test_code"])

        if result["all_passed"]:
            alarm.stop()
            elapsed_final = time.time() - start_time
            mins, secs = divmod(int(elapsed_final), 60)
            print()
            print("=" * 60)
            print("  正解！ 目覚ましを停止しました！")
            print(f"  所要時間: {mins}分{secs}秒 | 挑戦回数: {attempt + 1}回")
            print("=" * 60)
            print()
            save_result(problem, solution, elapsed_final, attempt + 1)
            break
        else:
            print("\n不正解です。")
            for failure in result["failures"]:
                print(f"  - {failure}")
            print()
            attempt += 1
            input("Enterキーで再挑戦...")


if __name__ == "__main__":
    main()
