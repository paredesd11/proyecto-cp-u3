"""
Rutas adicionales para captura de fotos desde dashboard
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import List
import os
from datetime import datetime
import shutil

router = APIRouter()

PHOTOS_DIR = 'ml_system/training_photos'
STATES = ['ATENTO', 'DORMIDO', 'DISTRAIDO']

# Crear carpetas
for state in STATES:
    os.makedirs(os.path.join(PHOTOS_DIR, state), exist_ok=True)

@router.post("/capture-photo")
async def capture_photo(
    photo: UploadFile = File(...),
    state: str = Form(...)
):
    """
    Guarda una foto capturada desde el dashboard
    """
    if state not in STATES:
        raise HTTPException(status_code=400, detail=f"Estado inválido. Debe ser: {STATES}")
    
    # Generar nombre único
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"{state}_{timestamp}.jpg"
    filepath = os.path.join(PHOTOS_DIR, state, filename)
    
    # Guardar archivo
    try:
        with open(filepath, 'wb') as f:
            shutil.copyfileobj(photo.file, f)
        
        return {
            "status": "success",
            "state": state,
            "filename": filename,
            "path": filepath
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/photo-counts")
async def get_photo_counts():
    """
    Retorna contadores de fotos por estado
    """
    counts = {}
    
    for state in STATES:
        folder = os.path.join(PHOTOS_DIR, state)
        if os.path.exists(folder):
            counts[state] = len([f for f in os.listdir(folder) if f.endswith('.jpg')])
        else:
            counts[state] = 0
    
    return counts

@router.delete("/photos/{state}")
async def delete_photos(state: str):
    """
    Elimina todas las fotos de un estado
    """
    if state not in STATES:
        raise HTTPException(status_code=400, detail=f"Estado inválido")
    
    folder = os.path.join(PHOTOS_DIR, state)
    
    try:
        if os.path.exists(folder):
            shutil.rmtree(folder)
            os.makedirs(folder)
        
        return {"status": "success", "message": f"Fotos de {state} eliminadas"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/train-from-photos")
async def train_from_photos():
    """
    Entrena modelo usando fotos capturadas
    """
    import subprocess
    
    try:
        result = subprocess.run(
            ['python', 'ml_system/train_from_photos.py'],
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode == 0:
            # Parsear accuracy del output
            import re
            match = re.search(r'Accuracy: ([\d.]+)%', result.stdout)
            accuracy = float(match.group(1)) / 100 if match else 0.0
            
            return {
                "status": "success",
                "accuracy": accuracy,
                "output": result.stdout
            }
        else:
            raise HTTPException(
                status_code=500,
                detail=result.stderr or result.stdout
            )
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="Timeout en entrenamiento")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload-csv")
async def upload_csv(file: UploadFile = File(...)):
    """
    Sube archivos CSV de sesiones al directorio logs/
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Solo archivos CSV")
    
    try:
        # Guardar en logs/
        log_dir = 'logs'
        os.makedirs(log_dir, exist_ok=True)
        
        filepath = os.path.join(log_dir, file.filename)
        
        with open(filepath, 'wb') as f:
            content = await file.read()
            f.write(content)
        
        return {
            "status": "success",
            "filename": file.filename,
            "path": filepath,
            "message": "CSV subido exitosamente"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload-photos")
async def upload_photos(
    files: List[UploadFile] = File(...),
    state: str = Form(...)
):
    """
    Sube múltiples fotos a la carpeta de training
    """
    if state not in ['ATENTO', 'DORMIDO', 'DISTRAIDO']:
        raise HTTPException(status_code=400, detail="Estado inválido")
    
    try:
        photos_dir = os.path.join('ml_system', 'training_photos', state)
        os.makedirs(photos_dir, exist_ok=True)
        
        saved_files = []
        
        for file in files:
            if not file.filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                continue
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            filename = f"{state}_{timestamp}_{file.filename}"
            filepath = os.path.join(photos_dir, filename)
            
            with open(filepath, 'wb') as f:
                content = await file.read()
                f.write(content)
            
            saved_files.append(filename)
        
        return {
            "status": "success",
            "state": state,
            "count": len(saved_files),
            "files": saved_files
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
