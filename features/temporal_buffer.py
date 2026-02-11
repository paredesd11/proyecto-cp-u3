
from collections import deque
import numpy as np

class TemporalBuffer:
    def __init__(self, maxlen=300): # 300 frames ~ 10 seconds at 30fps
        self.buffer = deque(maxlen=maxlen)

    def add(self, feature_vector):
        self.buffer.append(feature_vector)

    def get_recent(self, n=30):
        if len(self.buffer) < n:
            return list(self.buffer)
        return list(self.buffer)[-n:]
