"""
Rutas de API para inferencia con modelo ML
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import sys
import os

# Agregar path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from ml_system.ml_classifier import MLClassifier

router = APIRouter()

# Inicializar clasificador ML
ml_classifier = MLClassifier()

class PredictionRequest(BaseModel):
    """Modelo de request para predicciones"""
    ear_left: float
    ear_right: float
    ear_avg: float
    gaze_score: float

class BatchPredictionRequest(BaseModel):
    """Modelo de request para predicciones por lotes"""
    features: list  # Lista de [ear_left, ear_right, ear_avg, gaze_score]

@router.post("/predict")
async def predict_status(request: PredictionRequest):
    """
    Predice el estado de atención basado en features
    
    Returns:
        prediction: "ATENTO", "DORMIDO", "DISTRAIDO"
        probabilities: Probabilidades por clase
        features: Features utilizados
    """
    if not ml_classifier.available:
        raise HTTPException(
            status_code=503,
            detail="Modelo ML no disponible. Entrena un modelo primero."
        )
    
    try:
        # Predicción de clase
        prediction = ml_classifier.predict(
            request.ear_left,
            request.ear_right,
            request.ear_avg,
            request.gaze_score
        )
        
        # Probabilidades
        probabilities = ml_classifier.predict_proba(
            request.ear_left,
            request.ear_right,
            request.ear_avg,
            request.gaze_score
        )
        
        return {
            "prediction": prediction,
            "probabilities": probabilities,
            "features": request.dict()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/predict-batch")
async def predict_batch(request: BatchPredictionRequest):
    """
    Predicción por lotes para múltiples frames
    """
    if not ml_classifier.available:
        raise HTTPException(
            status_code=503,
            detail="Modelo ML no disponible"
        )
    
    try:
        predictions = ml_classifier.predict_batch(request.features)
        
        return {
            "predictions": predictions,
            "count": len(predictions)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status")
async def ml_status():
    """
    Estado del clasificador ML
    """
    return {
        "available": ml_classifier.available,
        "model_path": ml_classifier.model_path,
        "loaded": ml_classifier.model is not None
    }

@router.post("/reload")
async def reload_model():
    """
    Recarga el modelo (útil después de reentrenar)
    """
    try:
        ml_classifier._load_model()
        
        return {
            "status": "success",
            "available": ml_classifier.available,
            "message": "Modelo recargado"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
