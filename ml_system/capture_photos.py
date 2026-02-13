"""
Sistema de captura de fotos para entrenamiento ML
Abre la cámara y permite capturar fotos clasificadas por estado
"""
import cv2
import os
from datetime import datetime
import time

class PhotoCapture:
    def __init__(self):
        self.states = ['ATENTO', 'DORMIDO', 'DISTRAIDO']
        self.base_dir = 'ml_system/training_photos'
        
        # Crear carpetas para cada estado
        for state in self.states:
            os.makedirs(os.path.join(self.base_dir, state), exist_ok=True)
        
        self.counts = {state: 0 for state in self.states}
        self._load_existing_counts()
    
    def _load_existing_counts(self):
        """Cuenta fotos existentes en cada carpeta"""
        for state in self.states:
            folder = os.path.join(self.base_dir, state)
            if os.path.exists(folder):
                self.counts[state] = len([f for f in os.listdir(folder) if f.endswith('.jpg')])
    
    def capture(self):
        """Inicia captura de fotos con cámara"""
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("[ERROR] No se pudo abrir la cámara")
            return
        
        print("\n" + "="*70)
        print("   CAPTURA DE FOTOS PARA ENTRENAMIENTO")
        print("="*70)
        print("\nInstrucciones:")
        print("  [A] - Capturar foto ATENTO")
        print("  [D] - Capturar foto DORMIDO")
        print("  [X] - Capturar foto DISTRAIDO")
        print("  [Q] - Salir\n")
        
        current_state = None
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Mostrar estado actual y contadores
            display_frame = frame.copy()
            y_offset = 30
            
            cv2.putText(display_frame, "Captura de Fotos - Entrenamiento ML", 
                       (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            y_offset += 40
            
            # Mostrar contadores
            for state in self.states:
                color = (0, 255, 0) if current_state == state else (255, 255, 255)
                text = f"{state}: {self.counts[state]} fotos"
                cv2.putText(display_frame, text, (10, y_offset), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                y_offset += 30
            
            # Instrucciones
            cv2.putText(display_frame, "A=ATENTO | D=DORMIDO | X=DISTRAIDO | Q=Salir", 
                       (10, frame.shape[0] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
            
            cv2.imshow('Captura de Fotos - Entrenamiento', display_frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            # Capturar fotos según tecla
            if key == ord('a'):
                self._save_photo(frame, 'ATENTO')
                current_state = 'ATENTO'
            elif key == ord('d'):
                self._save_photo(frame, 'DORMIDO')
                current_state = 'DORMIDO'
            elif key == ord('x'):
                self._save_photo(frame, 'DISTRAIDO')
                current_state = 'DISTRAIDO'
            elif key == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        # Resumen final
        print("\n" + "="*70)
        print("   RESUMEN DE CAPTURA")
        print("="*70)
        for state in self.states:
            print(f"  {state}: {self.counts[state]} fotos")
        print("="*70 + "\n")
    
    def _save_photo(self, frame, state):
        """Guarda una foto en la carpeta correspondiente"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"{state}_{timestamp}.jpg"
        filepath = os.path.join(self.base_dir, state, filename)
        
        cv2.imwrite(filepath, frame)
        self.counts[state] += 1
        print(f"[CAPTURA] {state}: {filename} guardada ({self.counts[state]} total)")

def main():
    print("\n" + "="*70)
    print("   SISTEMA DE CAPTURA DE FOTOS PARA ENTRENAMIENTO ML")
    print("="*70)
    print("\nEste sistema te permite capturar fotos con tu cámara")
    print("y clasificarlas manualmente como ATENTO, DORMIDO o DISTRAIDO.")
    print("\nLas fotos se guardarán en: ml_system/training_photos/")
    print("\nPresiona Enter para comenzar...")
    input()
    
    capturer = PhotoCapture()
    capturer.capture()
    
    print("\nCaptura finalizada. Las fotos están en ml_system/training_photos/")

if __name__ == '__main__':
    main()
