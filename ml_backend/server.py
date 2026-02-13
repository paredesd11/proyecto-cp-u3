"""
Servidor FastAPI independiente para ML (puerto 8001)
NO interfiere con el backend principal (puerto 8000)
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

# Agregar path para imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from ml_backend.training_routes import router as training_router
from ml_backend.inference_routes import router as inference_router
from ml_backend.auth import router as auth_router
from ml_backend.photo_routes import router as photo_router

app = FastAPI(
    title="ML Training API",
    description="API independiente para entrenamiento y gestión de modelos ML",
    version="1.0.0"
)

# CORS para permitir requests del admin dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(training_router, prefix="/api/training", tags=["training"])
app.include_router(inference_router, prefix="/api/inference", tags=["inference"])
app.include_router(photo_router, prefix="/api/training", tags=["photos"])

@app.get("/")
async def root():
    """Endpoint raíz del servidor ML"""
    return {
        "service": "ML Training API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "auth": "/api/auth",
            "training": "/api/training",
            "inference": "/api/inference",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """Health check del servicio"""
    import os
    
    model_exists = os.path.exists('ml_system/models/attention_rf.pkl')
    
    return {
        "status": "healthy",
        "model_available": model_exists
    }

if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "="*60)
    print("   🚀 INICIANDO ML BACKEND SERVER")
    print("="*60)
    print(f"\n   URL: http://localhost:8001")
    print(f"   Docs: http://localhost:8001/docs")
    print(f"\n   Ctrl+C para detener\n")
    
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8001,
        log_level="info"
    )
