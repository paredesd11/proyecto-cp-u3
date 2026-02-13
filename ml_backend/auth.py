"""
Autenticación para panel de administración
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()

# Credenciales de admin (cambiar en producción)
ADMIN_CREDENTIALS = {
    "username": "admin",
    "password": "admin123"  # ⚠️ Cambiar en producción
}

class LoginRequest(BaseModel):
    username: str
    password: str

@router.post("/login")
async def admin_login(credentials: LoginRequest):
    """
    Login de administrador
    """
    if (credentials.username == ADMIN_CREDENTIALS["username"] and
        credentials.password == ADMIN_CREDENTIALS["password"]):
        
        return {
            "status": "success",
            "role": "admin",
            "message": "Login exitoso",
            "token": "mock_token_admin"  # En producción usar JWT
        }
    
    raise HTTPException(
        status_code=401,
        detail="Credenciales inválidas"
    )

@router.get("/verify")
async def verify_session():
    """
    Verifica sesión de admin
    """
    # En producción, verificar JWT token
    return {
        "valid": True,
        "role": "admin"
    }
