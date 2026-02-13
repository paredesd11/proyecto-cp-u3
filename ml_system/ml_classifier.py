"""
Clasificador ML independiente (no modifica classifier.py existente)
Carga modelo entrenado y realiza predicciones
"""
import joblib
import numpy as np
import os

class MLClassifier:
    def __init__(self, model_path='ml_system/models/attention_rf.pkl'):
        self.model_path = model_path
        self.model = None
        self.available = False
        
        self._load_model()
    
    def _load_model(self):
        """Intenta cargar el modelo entrenado"""
        try:
            if os.path.exists(self.model_path):
                self.model = joblib.load(self.model_path)
                self.available = True
                print(f"[ML_CLASSIFIER] ✓ Modelo cargado: {self.model_path}")
                return True
            else:
                print(f"[ML_CLASSIFIER] ⚠ Modelo no encontrado: {self.model_path}")
                print(f"[ML_CLASSIFIER] Ejecuta: python ml_system/train_model.py")
                return False
        except Exception as e:
            print(f"[ML_CLASSIFIER] ❌ Error cargando modelo: {e}")
            self.available = False
            return False
    
    def predict(self, features):
        """
        Predice el estado basado en features
        
        Args:
            features: Lista de [ear_left, ear_right, ear_avg, gaze_score]
        
        Returns:
            str: "ATENTO", "DORMIDO", "DISTRAIDO" o None si no disponible
        """
        if not self.available or self.model is None:
            return None
        
        try:
            # Preparar features - aceptar tanto lista como array
            if isinstance(features, list):
                features = np.array([features])
            elif len(features.shape) == 1:
                features = features.reshape(1, -1)
            
            # Predecir
            prediction = self.model.predict(features)[0]
            
            return prediction
        except Exception as e:
            print(f"[ML_CLASSIFIER] Error en predicción: {e}")
            return None
    
    def predict_batch(self, features_list):
        """
        Predicción por lotes
        
        Args:
            features_list: Lista de [ear_left, ear_right, ear_avg, gaze_score]
        
        Returns:
            list: Lista de predicciones
        """
        if not self.available or self.model is None:
            return None
        
        try:
            features = np.array(features_list)
            predictions = self.model.predict(features)
            return predictions.tolist()
        except Exception as e:
            print(f"[ML_CLASSIFIER] Error en predicción batch: {e}")
            return None
    
    def predict_proba(self, ear_left, ear_right, ear_avg, gaze_score):
        """
        Predice probabilidades de cada clase
        
        Returns:
            dict: {"ATENTO": prob, "DORMIDO": prob, "DISTRAIDO": prob}
        """
        if not self.available or self.model is None:
            return None
        
        try:
            features = np.array([[ear_left, ear_right, ear_avg, gaze_score]])
            proba = self.model.predict_proba(features)[0]
            classes = self.model.classes_
            
            return {cls: float(prob) for cls, prob in zip(classes, proba)}
        except Exception as e:
            print(f"[ML_CLASSIFIER] Error en predict_proba: {e}")
            return None

if __name__ == '__main__':
    # Test del clasificador
    print("Probando MLClassifier...")
    
    classifier = MLClassifier()
    
    if classifier.available:
        
        test_features = [0.30, 0.28, 0.29, 0.8]  # [ear_left, ear_right, ear_avg, gaze_score]
        
        prediction = classifier.predict(test_features)
        print(f"\nPredicción: {prediction}")
        
        probas = classifier.predict_proba(0.30, 0.28, 0.29, 0.8)
        print(f"Probabilidades: {probas}")
    else:
        print("\n⚠ Modelo no disponible. Entrena primero:")
        print("  python ml_system/train_model.py")
