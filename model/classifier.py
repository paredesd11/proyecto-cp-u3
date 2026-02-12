import numpy as np
from collections import deque

class StateClassifier:
    def __init__(self):
        # Configuración según requerimiento usuario
        self.EAR_THRESHOLD = 0.21
        self.SLEEP_FRAMES = 15   # ~0.5 segundos a 30 FPS - detección rápida
        self.DISTRACTION_RATIO = 0.30  # AJUSTADO: detección casi inmediata (30% de frames distraídos)
        self.BUFFER_SIZE = 30    # ~1 segundo de historia para respuesta más rápida
        self.GAZE_THRESHOLD = 0.4  # Umbral para considerar "no mirando pantalla"
        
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
        # Reducido a 10 frames (~0.3 segundos) para respuesta casi inmediata
        if len(self.buffer) < 10:
            return "CALIBRANDO"
            
        # Convertir a numpy para análisis rápido
        data = np.array(self.buffer)
        ear_values = data[:, 0]
        gaze_values = data[:, 1]
        
        # DEBUG: Logging reducido - comentado para evitar spam
        # if len(self.buffer) == self.BUFFER_SIZE:
        #     print(f"[CLASSIFIER] Buffer: EAR_avg={np.mean(ear_values):.3f} Gaze_avg={np.mean(gaze_values):.3f}")
        
        # 🔴 1. Detectar dormido (buffer temporal)
        # Contamos cuántos frames en el buffer tienen EAR bajo
        closed_eyes_count = np.sum(ear_values < self.EAR_THRESHOLD)
        
        # Si la mayoría del tiempo reciente (1.5s) estuvo con ojos cerrados...
        if closed_eyes_count > self.SLEEP_FRAMES:
            print(f"[CLASSIFIER] DORMIDO: {closed_eyes_count}/{self.SLEEP_FRAMES} frames con ojos cerrados")
            return "DORMIDO"
            
        # 🟡 2. Detectar distraído (Gaze temporal)
        # Ratio de frames mirando fuera de pantalla
        # Usamos umbral más permisivo para reducir falsos positivos
        distraction_count = np.sum(gaze_values < self.GAZE_THRESHOLD)
        distraction_ratio = distraction_count / len(gaze_values)
        
        if distraction_ratio > self.DISTRACTION_RATIO:
            print(f"[CLASSIFIER] DISTRAIDO: {distraction_count}/{len(gaze_values)} frames con gaze<{self.GAZE_THRESHOLD}, ratio={distraction_ratio:.2f} > {self.DISTRACTION_RATIO}")
            return "DISTRAIDO"
            
        # 🟢 3. Si no cumple lo anterior
        print(f"[CLASSIFIER] ATENTO: closed={closed_eyes_count} distract_ratio={distraction_ratio:.2f}")
        return "ATENTO"
