"""
Rutas de API para entrenamiento de modelos
"""
from fastapi import APIRouter, HTTPException
import subprocess
import json
import os
import glob

router = APIRouter()

@router.get("/datasets")
async def list_datasets():
    """
    Lista todos los datasets (CSVs de sesiones) disponibles
    """
    try:
        pattern = os.path.join('logs', 'session_*.csv')
        files = glob.glob(pattern)
        
        datasets_info = []
        for file in files:
            size = os.path.getsize(file)
            datasets_info.append({
                "filename": os.path.basename(file),
                "path": file,
                "size_bytes": size,
                "size_kb": round(size / 1024, 2)
            })
        
        return {
            "total": len(datasets_info),
            "datasets": datasets_info
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/train")
async def start_training():
    """
    Inicia el entrenamiento del modelo Random Forest
    Ejecuta ml_system/train_model.py
    """
    try:
        # Verificar que hay datos
        pattern = os.path.join('logs', 'session_*.csv')
        files = glob.glob(pattern)
        
        if not files:
            raise HTTPException(
                status_code=400,
                detail="No hay datasets disponibles. Graba sesiones primero."
            )
        
        # Ejecutar entrenamiento
        result = subprocess.run(
            ['python', 'ml_system/train_model.py'],
            capture_output=True,
            text=True,
            timeout=180,  # 3 minutos máximo
            cwd=os.getcwd()
        )
        
        if result.returncode == 0:
            return {
                "status": "success",
                "message": "Modelo entrenado exitosamente",
                "output": result.stdout,
                "model_path": "ml_system/models/attention_rf.pkl"
            }
        else:
            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Error durante entrenamiento",
                    "error": result.stderr,
                    "output": result.stdout
                }
            )
    
    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=504,
            detail="Timeout: Entrenamiento excedió 3 minutos"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metrics")
async def get_model_metrics():
    """
    Obtiene métricas del modelo actual
    """
    metadata_path = 'ml_system/models/metadata.json'
    
    try:
        if not os.path.exists(metadata_path):
            raise HTTPException(
                status_code=404,
                detail="No hay modelo entrenado. Ejecuta /train primero."
            )
        
        with open(metadata_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
        
        return metadata
    
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=500,
            detail="Error leyendo metadata del modelo"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/models")
async def list_models():
    """
    Lista modelos guardados
    """
    models_dir = 'ml_system/models'
    
    try:
        if not os.path.exists(models_dir):
            return {"total": 0, "models": []}
        
        pkl_files = glob.glob(os.path.join(models_dir, '*.pkl'))
        
        models_info = []
        for file in pkl_files:
            size = os.path.getsize(file)
            models_info.append({
                "filename": os.path.basename(file),
                "path": file,
                "size_kb": round(size / 1024, 2),
                "modified": os.path.getmtime(file)
            })
        
        return {
            "total": len(models_info),
            "models": models_info
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/models/{model_name}")
async def delete_model(model_name: str):
    """
    Elimina un modelo guardado
    """
    model_path = os.path.join('ml_system/models', model_name)
    
    if not os.path.exists(model_path):
        raise HTTPException(status_code=404, detail="Modelo no encontrado")
    
    try:
        os.remove(model_path)
        
        # Eliminar metadata si existe
        metadata_path = model_path.replace('.pkl', '_meta.json')
        if os.path.exists(metadata_path):
            os.remove(metadata_path)
        
        return {"status": "success", "message": f"Modelo {model_name} eliminado"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
