# Optional wake-word listener. This lightweight fallback uses cloud speech recognition,
# not a true always-on offline neural wake-word model. Push-to-talk remains the reliable mode.
import threading
import time
from audio.speech_to_text import listen_once

class WakeWordListener:
    def __init__(self, on_wake, phrase="aris"):
        self.on_wake = on_wake
        self.phrase = phrase.lower()
        self.running = False
        self.thread = None

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def _loop(self):
        while self.running:
            try:
                heard = listen_once(timeout=3, phrase_time_limit=3)
                if self.phrase in heard.lower():
                    self.on_wake()
            except Exception:
                time.sleep(1)

    def stop(self):
        self.running = False
