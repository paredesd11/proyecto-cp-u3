# 🎯 Sistema de Detección de Atención con Machine Learning

Sistema completo de detección de estados de atención (ATENTO, DORMIDO, DISTRAIDO) usando visión por computadora y Machine Learning.

---

## 📋 Requisitos Previos

- Python 3.10+
- Cámara web
- Windows/Linux/Mac

---

## 🚀 Inicio Rápido (Flujo en 2 Pasos)

### ⚠️ IMPORTANTE: Debes entrenar el modelo PRIMERO antes de usar el sistema

El sistema ha sido rediseñado para que **primero entrenes tu propio modelo ML** y luego lo uses para detección en tiempo real.

---

### PASO 1: Entrenar el Modelo ML ⭐ (OBLIGATORIO)

```bash
# 1. Instalar dependencias ML
pip install -r requirements_ml.txt

# 2. Ejecutar sistema de entrenamiento
python run_ml_system.py
```

**Se abrirá el Dashboard Admin automáticamente**

1. **Login:** `admin` / `admin123`

2. **Opciones para entrenar:**
   
   **Opción A - Captura de fotos (Recomendado):**
   - Click en "📸 Abrir Captura de Fotos"
   - Captura 30-50 fotos de cada estado:
     - **ATENTO**: Mira a la cámara con ojos abiertos
     - **DORMIDO**: Cierra los ojos completamente
     - **DISTRAIDO**: Mira hacia los lados
   - Click en "🚀 Entrenar Modelo"
   - Espera 1-2 minutos
   - ✅ Modelo listo!

   **Opción B - Subir archivos:**
   - Sube archivos CSV de sesiones previas
   - O sube fotos clasificadas manualmente
   - Click en "🚀 Iniciar Entrenamiento"
   
   **Opción C - Usar datos existentes:**
   - Si ya tienes archivos en `logs/`, el sistema los usará automáticamente
   - Click en "🚀 Iniciar Entrenamiento"

3. **Verificar accuracy:** Debe ser >85% mínimo

---

### PASO 2: Usar el Sistema de Detección

**Solo después de entrenar el modelo:**

```bash
# 1. Instalar dependencias del sistema principal
pip install -r requirements.txt

# 2. Ejecutar sistema de detección
python run_system.py
```

**El sistema:**
- ✅ Cargará el modelo ML entrenado
- ✅ Usará tu modelo personalizado para predicciones
- ✅ Detectará ATENTO/DORMIDO/DISTRAIDO en tiempo real
- ✅ Frontend automáticamente en http://localhost:5173

**Si no has entrenado el modelo,** verás un error con instrucciones claras

---

## 📸 Captura de Fotos para Entrenamiento

### Desde Dashboard Admin

1. Ejecuta: `python run_ml_system.py`
2. Login con `admin` / `admin123`
3. Click en "📸 Abrir Captura de Fotos"
4. La cámara se abrirá automáticamente
5. Captura fotos presionando:
   - **✓ ATENTO** (verde) - Mira a la cámara
   - **✗ DORMIDO** (rojo) - Cierra los ojos
   - **⚠ DISTRAIDO** (naranja) - Mira a los lados
6. Captura mínimo 30-50 fotos de cada estado
7. Click en "🚀 Entrenar Modelo"

### Desde Terminal (opcional)

```bash
python ml_system/capture_photos.py
```

---

## 🔄 Flujo de Trabajo Completo (NUEVO)

### 1. Entrenar Modelo ML (PRIMERO - OBLIGATORIO)

```bash
python run_ml_system.py
```

**Dashboard ML:**
- Login: `admin` / `admin123`
- Captura fotos O sube archivos  
- Entrena el modelo
- Verifica accuracy >85%

### 2. Usar Sistema de Detección (DESPUÉS)

```bash
python run_system.py
```

El sistema automáticamente:
- Carga tu modelo ML entrenado
- Usa el modelo para predicciones en tiempo real
- Muestra estado ATENTO/DORMIDO/DISTRAIDO

### 3. Mejorar el Modelo (Opcional)

Si la detección no es precisa:
- Vuelve a `python run_ml_system.py`
- Captura más fotos de situaciones problemáticas
- Re-entrena el modelo
- Vuelve a probar con `python run_system.py`

---

## 📁 Estructura del Proyecto

```
arquitectura-multi-etapa/
│
├── 🎮 SISTEMA PRINCIPAL
│   ├── backend/
│   │   └── main.py              # Backend FastAPI (puerto 8000)
│   ├── frontend/
│   │   └── src/                 # React frontend (puerto 5173)
│   ├── model/
│   │   └── classifier.py        # Clasificador basado en reglas
│   ├── preprocessing/
│   │   └── face_process.py      # Procesamiento facial MediaPipe
│   ├── features/
│   │   ├── ear.py               # Eye Aspect Ratio
│   │   └── gaze.py              # Estimación de mirada
│   ├── run_system.py            # 🚀 Ejecutar sistema principal
│   └── requirements.txt
│
├── 🤖 SISTEMA ML
│   ├── ml_system/
│   │   ├── data_processor.py    # Procesador de CSVs
│   │   ├── train_model.py       # Entrenamiento desde CSVs
│   │   ├── train_from_photos.py # Entrenamiento desde fotos
│   │   ├── capture_photos.py    # Captura interactiva
│   │   └── ml_classifier.py     # Clasificador ML
│   ├── ml_backend/
│   │   ├── server.py            # API ML (puerto 8001)
│   │   ├── training_routes.py   # Endpoints de entrenamiento
│   │   ├── inference_routes.py  # Endpoints de inferencia
│   │   ├── photo_routes.py      # Endpoints de fotos
│   │   └── auth.py              # Autenticación
│   ├── admin_dashboard/
│   │   ├── index.html           # Dashboard principal
│   │   ├── capture.html         # Captura de fotos
│   │   ├── login.html           # Login admin
│   │   ├── css/admin.css
│   │   └── js/app.js
│   ├── run_ml_system.py         # 🚀 Ejecutar sistema ML
│   └── requirements_ml.txt
│
├── 📊 DATOS
│   ├── logs/                    # Sesiones CSV generadas
│   ├── ml_system/
│   │   ├── datasets/            # Train/test splits
│   │   ├── models/              # Modelos entrenados
│   │   └── training_photos/     # Fotos capturadas
│
└── 📖 DOCUMENTACIÓN
    ├── README.md                # 👈 Este archivo
    ├── ML_README.md             # Detalles del sistema ML
    └── PHOTO_TRAINING.md        # Guía de captura de fotos
```

---

## 🔧 Solución de Problemas

### Error: "No module named 'X'"

```bash
pip install -r requirements.txt
pip install -r requirements_ml.txt
```

### Error: "No se puede abrir la cámara"

- Verifica que no hay otra aplicación usando la cámara
- Cierra cualquier instancia previa del sistema
- En Windows: verifica permisos de cámara

### Error: "Port already in use"

```bash
# Matar procesos en puertos
# Linux/Mac:
lsof -ti:8000 | xargs kill -9
lsof -ti:5173 | xargs kill -9

# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Sistema principal detecta solo ATENTO

El sistema funciona correctamente. Los umbrales están ajustados para ser conservadores:
- **DORMIDO:** Requiere 15 frames con ojos cerrados
- **DISTRAIDO:** Requiere 30% del tiempo con gaze < 0.42

Para cambiar umbrales, edita `model/classifier.py`

### Modelo ML con baja accuracy en DORMIDO/DISTRAIDO

Los datos están desbalanceados (más ATENTO que otros estados). Soluciones:
1. Captura más fotos de DORMIDO y DISTRAIDO manualmente
2. Usa el sistema principal más tiempo y genera más variedad de estados
3. Ajusta pesos de clases en el entrenamiento

---

## 📊 Métricas Actuales

**Sistema basado en reglas:**
- Tasa de detección: >95% en condiciones ideales
- Latencia: <50ms por frame

**Modelo ML (Random Forest):**
- Accuracy global: ~95.6%
- ATENTO: Precision 96%, Recall 99%
- DORMIDO: Limitado por desbalance de datos
- DISTRAIDO: Precision 70%, Recall 48%

---

## 🎯 Casos de Uso

### 1. Desarrollo y Testing
```bash
python run_system.py
```

### 2. Generación de Datasets
```bash
# Generar logs durante 1 hora de uso
python run_system.py
# Los CSVs estarán en logs/
```

### 3. Entrenamiento ML
```bash
python run_ml_system.py
# Usar dashboard para entrenar
```

### 4. Captura Manual de Datos
```bash
python run_ml_system.py
# Dashboard > Captura de Fotos
```

---

## 🚀 Comandos Rápidos

```bash
# ⭐ PRIMERO: Entrenar modelo (obligatorio)
python run_ml_system.py
# Dashboard > Capturar fotos > Entrenar > Verificar accuracy

# ⭐ DESPUÉS: Usar sistema de detección  
python run_system.py
# Sistema cargará tu modelo ML entrenado

# Opcional: Entrenar solo desde terminal
python ml_system/train_model.py  # Desde CSVs
python ml_system/train_from_photos.py  # Desde fotos
```

---

## 📝 Notas Importantes

1. ⚠️ **El sistema principal REQUIERE modelo ML entrenado** - No funcionará sin él
2. **Primero entrena, luego usa** - El flujo es secuencial
3. **Modelo personalizado** - Cada usuario entrena su propio modelo
4. **Los modelos persisten** - Una vez entrenado, se guarda para futuros usos
5. **Accuracy mínimo: 85%** - Si es menor, captura más fotos variadas

---

## 🆘 Ayuda Adicional

- **README:** Ver este archivo
- **Manual Usuario:** Ver `MANUAL_USUARIO.md`
- **API Docs:** http://localhost:8001/docs (cuando ML system está corriendo)

---

## ✅ Verificación Rápida

### Test 1: Entrenar Modelo
```bash
python run_ml_system.py
# Login: admin / admin123
# Captura 100+ fotos (30 de cada estado)
# Entrena modelo
# Verifica accuracy >85%
```

### Test 2: Usar Sistema
```bash
python run_system.py
# Abre http://localhost:5173
# Debe ver cámara y predicción ML correcta
```

---

## 📞 Resumen Ejecutivo

**¿Qué hace este proyecto?**
Sistema de detección de atención que usa Machine Learning personalizado para cada usuario.

**¿Cómo lo uso?**
1. `python run_ml_system.py` - Entrenar modelo ML
2. `python run_system.py` - Usar sistema de detección

**¿Por qué entrenar primero?**
Cada usuario tiene caract características faciales únicas. El modelo aprende TUS patterns específicos para mejor accuracy.

**¿Cuántos datos necesito?**
Mínimo 30 fotos por estado (ATENTO, DORMIDO, DISTRAIDO). Recomendado: 50+ cada uno.

---

## 🔄 Diagrama de Flujo con Comandos

### Flujo Completo Paso a Paso

```
        ┌─────────────────────────┐
        │        Inicio           │
        └───────────┬─────────────┘
                    │
                    ▼
        ┌─────────────────────────────────┐
        │  Instalar dependencias_ml.txt   │
        │                                 │
        │  pip install -r                 │
        │    requirements_ml.txt          │
        └───────────┬─────────────────────┘
                    │
                    ▼
        ┌─────────────────────────────────┐
        │  python run_ml_system.py        │
        └───────────┬─────────────────────┘
                    │
                    ▼
              ╱───────────╲
            ╱               ╲
          ╱   ¿Tiene modelo?  ╲
          ╲                   ╱
            ╲               ╱
              ╲───┬───┬───╱
                  │   │
              No  │   │ Sí
                  │   │
                  │   └──────────────────┐
                  │                      │
                  ▼                      │
    ┌──────────────────────────────┐    │
    │  Capturar Fotos 30+ cada est │    │
    │                              │    │
    │  • ATENTO                    │    │
    │  • DORMIDO                   │    │
    │  • DISTRAIDO                 │    │
    └──────────────┬───────────────┘    │
                   │                     │
                   ▼                     │
    ┌──────────────────────────────┐    │
    │     Entrenar Modelo          │    │
    │                              │    │
    │  Click "🚀 Entrenar"        │    │
    │  Espera 1-2 minutos          │    │
    └──────────────┬───────────────┘    │
                   │                     │
                   ▼                     │
    ┌──────────────────────────────┐    │
    │      Modelo listo            │◄───┘
    │                              │
    │  Accuracy >85%               │
    └──────────────┬───────────────┘
                   │
                   ▼
    ┌─────────────────────────────────┐
    │  pip install -r requirements.txt│
    └──────────────┬──────────────────┘
                   │
                   ▼
    ┌─────────────────────────────────┐
    │   python run_system.py          │
    └──────────────┬──────────────────┘
                   │
                   ▼
    ┌─────────────────────────────────┐
    │  Verificar detección correcta   │
    │                                 │
    │  Sistema usa modelo ML          │
    │  http://localhost:5173          │
    └─────────────────────────────────┘
```

### Comandos en Secuencia

```bash
# 1️⃣ Entrenar el modelo primero
pip install -r requirements_ml.txt
python run_ml_system.py
# → Login: admin / admin123
# → Captura 30+ fotos de cada estado
# → Entrenar → Verificar accuracy >85%

# 2️⃣ Después usar el sistema
pip install -r requirements.txt  
python run_system.py
# → Sistema carga tu modelo ML entrenado
# → Abre http://localhost:5173
```

---

**¡Listo para usar!** 🎉
