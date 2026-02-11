import numpy as np
from collections import deque

class StateClassifier:
    def __init__(self):
        # Configuración según requerimiento usuario
        self.EAR_THRESHOLD = 0.21
        self.SLEEP_FRAMES = 45   # ~1.5 segundos a 30 FPS
        self.DISTRACTION_RATIO = 0.6
        self.BUFFER_SIZE = 60    # ~2 segundos de historia
        
        # Buffer de historial: (ear, gaze_score)
        # gaze_score: 1.0 (mirando pantalla), 0.0 (mirando fuera)
        self.buffer = deque(maxlen=self.BUFFER_SIZE)
        
    def update(self, ear, gaze_score):
        """Agrega nuevo frame al buffer"""
        # Si ear es None (no cara), asumimos datos nulos o mantenemos
        # Por seguridad, si no hay cara, deberíamos manejarlo fuera, 
        # pero si llega aquí, guardamos.
        self.buffer.append((ear, gaze_score))
        
    def classify(self):
        """
        Retorna el estado basado en el historial reciente
        """
        if len(self.buffer) < 30:
            return "CALIBRANDO"
            
        # Convertir a numpy para análisis rápido
        data = np.array(self.buffer)
        ear_values = data[:, 0]
        gaze_values = data[:, 1]
        
        # 🔴 1. Detectar dormido (buffer temporal)
        # Contamos cuántos frames en el buffer tienen EAR bajo
        closed_eyes_count = np.sum(ear_values < self.EAR_THRESHOLD)
        
        # Si la mayoría del tiempo reciente (1.5s) estuvo con ojos cerrados...
        if closed_eyes_count > self.SLEEP_FRAMES:
            return "DORMIDO"
            
        # 🟡 2. Detectar distraído (Gaze temporal)
        # Ratio de frames mirando fuera de pantalla
        # Asumimos que gaze_score = 0 es "no pantalla"
        distraction_ratio = np.sum(gaze_values < 0.5) / len(gaze_values)
        
        if distraction_ratio > self.DISTRACTION_RATIO:
            return "DISTRAIDO"
            
        # 🟢 3. Si no cumple lo anterior
        return "ATENTO"
