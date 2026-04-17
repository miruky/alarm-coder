#!/usr/bin/env python3
"""アラーム音をループ再生するスクリプト

Claude Code Desktop のスケジュールタスクから呼び出される。
pkill -f alarm_loop.py で停止可能。
"""

import subprocess
import time
import signal
import sys
import os


def handler(signum, frame):
    sys.exit(0)


signal.signal(signal.SIGTERM, handler)
signal.signal(signal.SIGINT, handler)

# PIDファイルを作成（停止時に使用）
pid_file = "/tmp/alarm-coder.pid"
with open(pid_file, "w") as f:
    f.write(str(os.getpid()))

SOUND = "/System/Library/Sounds/Ping.aiff"
SAY_INTERVAL = 30
last_say = 0

print("ALARM STARTED")

while True:
    subprocess.run(["afplay", SOUND], capture_output=True, timeout=5)

    now = time.time()
    if now - last_say > SAY_INTERVAL:
        subprocess.Popen(
            ["say", "-v", "Kyoko", "起きてください。コーディングの時間です。"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        last_say = now

    time.sleep(1.5)
