import json
import os
import hashlib

AUTH_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'users.json')

# Ensure data directory exists
os.makedirs(os.path.dirname(AUTH_FILE), exist_ok=True)

def _load_users():
    if not os.path.exists(AUTH_FILE):
        return {}
    try:
        with open(AUTH_FILE, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if not content:
                return {}
            return json.loads(content)
    except json.JSONDecodeError as e:
        print(f"[AUTH] Error parsing users.json: {e}")
        # Backup corrupted file and return empty dict
        try:
            backup_file = AUTH_FILE + '.backup'
            import shutil
            shutil.copy(AUTH_FILE, backup_file)
            print(f"[AUTH] Backup created: {backup_file}")
        except:
            pass
        return {}
    except Exception as e:
        print(f"[AUTH] Error loading users: {e}")
        return {}

def _save_users(users):
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(AUTH_FILE), exist_ok=True)
        with open(AUTH_FILE, 'w', encoding='utf-8') as f:
            json.dump(users, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"[AUTH] Error saving users: {e}")
        raise

def _hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password):
    try:
        if not username or not username.strip():
            return False, "El nombre de usuario no puede estar vacío"
        if not password or len(password) < 1:
            return False, "La contraseña no puede estar vacía"
            
        username = username.strip()
        users = _load_users()
        if username in users:
            return False, "Usuario ya existe"
        
        import datetime
        users[username] = {
            "password": _hash_password(password),
            "created_at": datetime.datetime.now().isoformat()
        }
        _save_users(users)
        return True, "Usuario registrado exitosamente"
    except Exception as e:
        print(f"[AUTH] Register error: {e}")
        return False, f"Error al registrar usuario: {str(e)}"

def authenticate_user(username, password):
    try:
        if not username or not username.strip():
            return False, "El nombre de usuario no puede estar vacío"
        if not password:
            return False, "La contraseña no puede estar vacía"
            
        username = username.strip()
        users = _load_users()
        if username not in users:
            return False, "Usuario no encontrado"
        
        stored_password = users[username].get("password")
        if not stored_password:
            return False, "Error: usuario sin contraseña almacenada"
        
        if stored_password == _hash_password(password):
            return True, "Login exitoso"
        else:
            return False, "Contraseña incorrecta"
    except Exception as e:
        print(f"[AUTH] Authenticate error: {e}")
        return False, f"Error al autenticar: {str(e)}"
