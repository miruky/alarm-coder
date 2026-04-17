"""アラーム音の管理"""

import subprocess
import threading
import time
import sys


class AlarmManager:
    """macOS のシステムサウンドと音声合成でアラームを鳴らす"""

    SOUND = "/System/Library/Sounds/Ping.aiff"
    SAY_INTERVAL = 30

    def __init__(self, quiet: bool = False):
        self.quiet = quiet
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        if self.quiet:
            return
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()

    def _loop(self):
        last_say = 0.0

        while not self._stop.is_set():
            try:
                subprocess.run(
                    ["afplay", self.SOUND],
                    capture_output=True,
                    timeout=5,
                )
            except (subprocess.TimeoutExpired, FileNotFoundError):
                # afplay が存在しない環境ではベル文字にフォールバック
                sys.stdout.write("\a")
                sys.stdout.flush()

            now = time.time()
            if now - last_say > self.SAY_INTERVAL:
                try:
                    subprocess.Popen(
                        [
                            "say",
                            "-v",
                            "Kyoko",
                            "起きてください。コーディングの時間です。",
                        ],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                except FileNotFoundError:
                    pass
                last_say = now

            if self._stop.wait(timeout=1.5):
                break
