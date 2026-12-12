import threading
import pyttsx3

class SpeechOutput:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 165)
        self.lock = threading.Lock()

    def speak(self, text):
        def worker():
            with self.lock:
                try:
                    self.engine.say(str(text))
                    self.engine.runAndWait()
                except Exception:
                    pass
        threading.Thread(target=worker, daemon=True).start()

    def stop(self):
        try:
            self.engine.stop()
        except Exception:
            pass
