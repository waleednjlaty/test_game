import math
import array
import pygame


class Audio:
    """Optional synthesized tones; disables cleanly if the audio device is unavailable."""

    def __init__(self):
        self.available = False
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1)
            self.available = True
        except pygame.error:
            pass

    def tone(self, frequency=180, duration=0.12, volume=0.18):
        if not self.available:
            return
        sample_rate = 22050
        count = int(sample_rate * duration)
        samples = array.array("h")
        for i in range(count):
            envelope = max(0.0, 1 - i / count)
            samples.append(int(32767 * volume * envelope * math.sin(2 * math.pi * frequency * i / sample_rate)))
        try:
            pygame.mixer.Sound(buffer=samples.tobytes()).play()
        except pygame.error:
            pass

    def close(self):
        if self.available:
            pygame.mixer.quit()
