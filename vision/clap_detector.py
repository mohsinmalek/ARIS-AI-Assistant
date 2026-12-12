# Experimental clap detector. Requires PyAudio + NumPy; tune threshold for room noise.
import threading, time
import numpy as np
import pyaudio

class ClapDetector:
    def __init__(self, on_clap, threshold=9000, cooldown=1.5):
        self.on_clap = on_clap
        self.threshold = threshold
        self.cooldown = cooldown
        self.running = False
        self.last = 0
        self.pa = None
        self.stream = None

    def start(self):
        if self.running:
            return
        self.pa = pyaudio.PyAudio()
        self.running = True
        self.stream = self.pa.open(format=pyaudio.paInt16, channels=1, rate=16000,
                                   input=True, frames_per_buffer=512, stream_callback=self._callback)
        self.stream.start_stream()

    def _callback(self, in_data, frame_count, time_info, status):
        if self.running:
            samples = np.frombuffer(in_data, dtype=np.int16)
            rms = float(np.sqrt(np.mean(samples.astype(np.float32) ** 2))) if len(samples) else 0
            now = time.time()
            if rms > self.threshold and now - self.last > self.cooldown:
                self.last = now
                threading.Thread(target=self.on_clap, daemon=True).start()
        return (None, pyaudio.paContinue)

    def stop(self):
        self.running = False
        try:
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
            if self.pa:
                self.pa.terminate()
        except Exception:
            pass
