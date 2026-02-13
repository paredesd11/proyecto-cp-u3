"""
Entrenamiento ML usando fotos capturadas manualmente
Procesa imágenes guardadas en training_photos/ y entrena modelo
"""
import cv2
import numpy as np
import os
import glob
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib
import json
from datetime import datetime

# MediaPipe para detección facial
import mediapipe as mp

class ImageTrainer:
    def __init__(self):
        self.photos_dir = 'ml_system/training_photos'
        self.states = ['ATENTO', 'DORMIDO', 'DISTRAIDO']
        
        # Inicializar MediaPipe
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.25,
            min_tracking_confidence=0.25
        )
    
    def extract_features(self, image_path):
        """Extrae features (EAR, gaze) de una imagen"""
        img = cv2.imread(image_path)
        if img is None:
            return None
        
        # Convertir a RGB
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Detectar rostro
        results = self.face_mesh.process(rgb)
        
        if not results.multi_face_landmarks:
            return None
        
        landmarks = results.multi_face_landmarks[0].landmark
        h, w = img.shape[:2]
        
        # Calcular EAR (simplificado)
        # Ojo izquierdo: landmarks 33, 133, 160, 144, 158, 153
        left_eye = [
            (landmarks[33].x * w, landmarks[33].y * h),
            (landmarks[160].x * w, landmarks[160].y * h),
            (landmarks[158].x * w, landmarks[158].y * h),
            (landmarks[133].x * w, landmarks[133].y * h),
            (landmarks[153].x * w, landmarks[153].y * h),
            (landmarks[144].x * w, landmarks[144].y * h)
        ]
        
        # Ojo derecho: landmarks 263, 362, 387, 373, 385, 380
        right_eye = [
            (landmarks[263].x * w, landmarks[263].y * h),
            (landmarks[387].x * w, landmarks[387].y * h),
            (landmarks[385].x * w, landmarks[385].y * h),
            (landmarks[362].x * w, landmarks[362].y * h),
            (landmarks[380].x * w, landmarks[380].y * h),
            (landmarks[373].x * w, landmarks[373].y * h)
        ]
        
        def calculate_ear(eye):
            # EAR = (||p2-p6|| + ||p3-p5||) / (2 * ||p1-p4||)
            p1, p2, p3, p4, p5, p6 = eye
            vertical1 = np.linalg.norm(np.array(p2) - np.array(p6))
            vertical2 = np.linalg.norm(np.array(p3) - np.array(p5))
            horizontal = np.linalg.norm(np.array(p1) - np.array(p4))
            
            if horizontal == 0:
                return 0
            
            ear = (vertical1 + vertical2) / (2.0 * horizontal)
            return ear
        
        ear_left = calculate_ear(left_eye)
        ear_right = calculate_ear(right_eye)
        ear_avg = (ear_left + ear_right) / 2.0
        
        # GazeScore simplificado (usar posición de pupila)
        # Para simplificar, usamos 0.5 por defecto
        gaze_score = 0.5
        
        return [ear_left, ear_right, ear_avg, gaze_score]
    
    def load_dataset(self):
        """Carga fotos y extrae features"""
        X = []
        y = []
        
        print("\n" + "="*60)
        print("   CARGANDO DATASET DE FOTOS")
        print("="*60)
        
        for state in self.states:
            folder = os.path.join(self.photos_dir, state)
            if not os.path.exists(folder):
                print(f"[ADVERTENCIA] No existe carpeta: {folder}")
                continue
            
            photos = glob.glob(os.path.join(folder, '*.jpg'))
            print(f"\n[{state}] Procesando {len(photos)} fotos...")
            
            for i, photo_path in enumerate(photos):
                features = self.extract_features(photo_path)
                if features is not None:
                    X.append(features)
                    y.append(state)
                
                if (i + 1) % 10 == 0:
                    print(f"  Procesadas {i + 1}/{len(photos)} fotos...")
            
            print(f"  OK {len([yi for yi in y if yi == state])} features extraídas")
        
        return np.array(X), np.array(y)
    
    def train(self):
        """Entrena modelo con fotos"""
        print("\n" + "="*60)
        print("   ENTRENAMIENTO CON FOTOS CAPTURADAS")
        print("="*60)
        
        # Cargar dataset
        X, y = self.load_dataset()
        
        if len(X) == 0:
            print("\n[ERROR] No hay fotos para entrenar.")
            print("Ejecuta primero: python ml_system/capture_photos.py")
            return
        
        print(f"\n[DATASET] Total: {len(X)} muestras")
        print(f"[BALANCE] Distribución:")
        unique, counts = np.unique(y, return_counts=True)
        for label, count in zip(unique, counts):
            print(f"  {label}: {count}")
        
        # Split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, stratify=y, random_state=42
        )
        
        print(f"\n[SPLIT] Train: {len(X_train)} | Test: {len(X_test)}")
        
        # Entrenar
        print("\n[ENTRENAMIENTO] Entrenando Random Forest...")
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        model.fit(X_train, y_train)
        print("  OK Modelo entrenado")
        
        # Evaluar
        print("\n[EVALUACION] Evaluando modelo...")
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\n  Accuracy: {accuracy:.2%}")
        print("\n  Reporte de clasificación:")
        print(classification_report(y_test, y_pred))
        
        # Guardar
        print("\n[GUARDADO] Guardando modelo...")
        os.makedirs('ml_system/models', exist_ok=True)
        
        model_path = 'ml_system/models/attention_rf_photos.pkl'
        joblib.dump(model, model_path)
        
        metadata = {
            'trained_at': datetime.now().isoformat(),
            'model_type': 'RandomForestClassifier (from photos)',
            'accuracy': float(accuracy),
            'train_size': len(X_train),
            'test_size': len(X_test),
            'classes': unique.tolist()
        }
        
        with open('ml_system/models/metadata_photos.json', 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"  OK Modelo guardado: {model_path}")
        print("\n" + "="*60)
        print("   ENTRENAMIENTO COMPLETADO")
        print("="*60)

if __name__ == '__main__':
    trainer = ImageTrainer()
    trainer.train()
