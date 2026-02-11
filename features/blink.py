
class BlinkDetector:
    def __init__(self, ear_threshold=0.21, consecutive_frames=3):
        self.EAR_THRESHOLD = ear_threshold
        self.CONSECUTIVE_FRAMES = consecutive_frames
        self.counter = 0
        self.total_blinks = 0

    def update(self, ear):
        if ear < self.EAR_THRESHOLD:
            self.counter += 1
        else:
            if self.counter >= self.CONSECUTIVE_FRAMES:
                self.total_blinks += 1
            self.counter = 0
        return self.total_blinks
