# Sistema de Detección de Atención de Estudiantes Universitarios

Sistema de monitoreo de atención en tiempo real diseñado con una **Arquitectura Multi-Etapa** robusta y escalable. Utiliza visión por computadora avanzada y lógica temporal para determinar el estado de atención del estudiante con alta precisión.

## 🏗️ Arquitectura Multi-Etapa

El sistema procesa el flujo de video a través de una tubería (pipeline) de 6 etapas diferenciadas, cada una optimizada para su función específica:

### 📐 Diagrama de Flujo de Datos

```mermaid
graph TD
    A[Cámara Web] -->|Video Stream| B(Etapa 1: Captura)
    B -->|Frames Asíncronos| C(Etapa 2: Preprocesamiento)
    
    subgraph "Backend (Python)"
        C -->|Mejora de Imagen| D{¿Detección IA?}
        D -->|Sí| E[MediaPipe Mesh]
        D -->|No| F[Backup Haar]
        
        E --> G(Etapa 3: Características)
        F --> G
        
        G -->|EAR + Mirada + Postura| H(Etapa 4: Clasificación)
        H -->|Buffer Temporal| I{Decisión}
        I -->|ATENTO| J[Estado Final]
        I -->|DORMIDO| J
        I -->|DISTRAIDO| J
        
        J --> K(Etapa 5: API & WebSocket)
    end
    
    K -->|JSON + Base64| L(Etapa 6: Frontend)
    L -->|Feedback Visual| M[Usuario]
```


### 📸 Etapa 1: Captura de Video (`capture/`)
- **Motor**: `OpenCV` + Threading.
- **Función**: Adquisición asíncrona de imágenes desde la cámara web.
- **Optimización**: Mantiene un buffer de solo el último frame para reducir latencia al mínimo (<10ms).
- **Fallbacks**: Gestión automática de desconexión/reconexión de cámara.

### 🧠 Etapa 2: Preprocesamiento Inteligente (`preprocessing/`)
- **Motor**: `MediaPipe Face Mesh` + `OpenCV`.
- **Mejora de Imagen**: Aplicación automática de **Ecualización de Histograma** para entornos con poca luz.
- **Detección Facial**:
    1.  **Detección Primaria (IA)**: Malla facial de 468 puntos de alta precisión.
    2.  **Detección de Respaldo (Backup)**: Algoritmo `Haar Cascade` optimizado que se activa automáticamente si la IA falla (ej. luz extrema, ángulos difíciles).

### 📐 Etapa 3: Extracción de Características (`features/`)
- **EAR (Eye Aspect Ratio)**: Cálculo geométrico preciso de la apertura ocular (ojo izquierdo y derecho).
- **Gaze Tracking (Mirada)**: Vectorización de la posición del iris para determinar si el estudiante mira a la pantalla o a los lados.
- **Head Pose**: Estimación de la orientación de la cabeza (Yaw, Pitch, Roll).

### ⏱️ Etapa 4: Clasificación Temporal (`model/`)
- **Motor**: `StateClassifier` con Buffer Histórico.
- **Lógica Temporal**: No decide por foto, sino por **tendencia**.
    - **Buffer**: Analiza los últimos 60 frames (2 segundos).
    - **Inercia**: Filtra ruidos momentáneos (parpadeos naturales, movimientos rápidos).
- **Estados**:
    - 🟢 **ATENTO**: Ojos abiertos, mirada en pantalla.
    - 🔴 **DORMIDO**: Cierre ocular sostenido (> 1.5 segundos). El parpadeo normal es ignorado.
    - 🟡 **DISTRAÍDO**: Mirada desviada o ausencia de rostro por tiempo prolongado.

### 🔌 Etapa 5: Backend & Comunicación (`backend/`)
- **Motor**: `FastAPI` (Asíncrono).
- **WebSocket**: Transmisión de datos (Video procesado + Estado + Métricas) en tiempo real al frontend.
- **Gestión de Sesión**: Control de usuarios, colas de multiprocesamiento y cierre seguro.
- **Persistencia**: Registro automático de logs y métricas en CSV para análisis posterior.

### 🖥️ Etapa 6: Interfaz de Usuario (`frontend/`)
- **Motor**: `React` + `Vite` + `TailwindCSS`.
- **Visualización**: Feedback visual inmediato (bordes de colores, indicadores de estado).
- **UX**: Diseño moderno, modo oscuro/claro, y feedback de conexión.

## 🛠️ Tecnologías y Herramientas

Este proyecto integra un stack tecnológico moderno y eficiente:

### Backend (Python)
- **Lenguaje**: Python 3.9+
- **Visión por Computadora**: `OpenCV`, `MediaPipe`, `NumPy`.
- **API**: `FastAPI`, `Uvicorn`, `WebSockets`.
- **Concurrencia**: `Multiprocessing` (para evitar bloqueos).

### Frontend (JavaScript)
- **Framework**: `React` + `Vite`.
- **Estilos**: `Tailwind CSS`.
- **Comunicación**: `react-use-websocket`.


## 📁 Estructura del Proyecto

```
ARQUITECTURA MULTI-ETAPA/
├── backend/              # Etapa 5: API y Orquestación
│   ├── main.py          # Núcleo del sistema (Multiprocessing)
│   └── auth.py          # Lógica de seguridad
├── capture/             # Etapa 1: Ingesta de Video
│   └── video_stream.py  # Driver de cámara asíncrono
├── preprocessing/       # Etapa 2: Limpieza y Detección
│   └── face_process.py  # Wrapper de MediaPipe + Haar backup
├── features/            # Etapa 3: Matemáticas Faciales
│   ├── ear.py          # Fórmulas de geometría ocular
│   └── metrics.py      # Cálculos de iris y vectores
├── model/              # Etapa 4: Cerebro de Decisión
│   └── classifier.py   # Máquina de estados con memoria temporal
├── logs/               # Almacenamiento de Sesiones (CSV)
├── frontend/           # Etapa 6: Presentación Visual
│   ├── src/
│   │   ├── components/  # Componentes React (Monitor, Login)
│   │   └── ...
├── requirements.txt    # Dependencias Backend
└── run_system.py      # Lanzador Unificado
```

## 🚀 Instalación y Configuración

### Prerrequisitos

1. **Python 3.9+**: Asegúrate de marcar "Add Python to PATH".
2. **Node.js**: Versión LTS recomendada.

### Configuración Rápida

1. **Crear entorno virtual**:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate
   ```

2. **Instalar dependencias**:
   ```powershell
   # Backend
   pip install -r requirements.txt
   
   # Frontend
   cd frontend
   npm install
   cd ..
   ```

## 🎯 Ejecución del Sistema

### Opción Recomendada: Lanzador Automático

Ejecuta todo (Backend + Frontend) con un solo comando:

```powershell
python run_system.py
```

El sistema abrirá automáticamente:
- Backend: `http://localhost:8000`
- Frontend: `http://localhost:5173`

### Solución de Problemas Comunes

- **Error Multimedia/Cámara**: Asegúrate de cerrar otras apps que usen la cámara (Zoom, Teams).
- **"MediaPipe no detecta"**: El sistema cambiará automáticamente al modo "Backup" (cuadro azul). Si persiste, mejora la iluminación.
- **Estado bloqueado en DISTRAÍDO**: Verifica que tu rostro esté iluminado y centrado. El sistema necesita ver tus ojos.

## 📊 Métricas y Logs

Cada sesión genera un archivo CSV en la carpeta `logs/` con:
- Marca de tiempo exacto.
- Valores crudos de EAR (izquierdo/derecho).
- Estado clasificado.
- Puntuación de Mirada (Gaze Score).

Esto permite un análisis post-sesión detallado de los patrones de atención del estudiante.

## 📄 Licencia

Este proyecto es un sistema académico de detección de atención para estudiantes universitarios.

## 👥 Autor

Sistema desarrollado con arquitectura multi-etapa para procesamiento eficiente de video en tiempo real.

---

## 🚀 Comandos de Ejecución Rápida

### Configuración Inicial (Solo primera vez)

```powershell
# 1. Crear entorno virtual
python -m venv .venv

# 2. Activar entorno virtual
.venv\Scripts\Activate

# 3. Instalar dependencias Python
pip install -r requirements.txt

# 4. Instalar dependencias del frontend
cd frontend
npm install
cd ..
```

### Ejecutar el Sistema

**Opción 1: Ejecución Automática (Recomendada)**
```powershell
# Asegúrate de tener el entorno virtual activado
.venv\Scripts\Activate

# Ejecutar sistema completo
python run_system.py
```

**Opción 2: Ejecución Manual**
```powershell
# Terminal 1 - Backend (con entorno virtual activado)
.venv\Scripts\Activate
python -m backend.main

# Terminal 2 - Frontend
cd frontend
npm run dev
```


### Cerrar el Sistema

**Si usaste `run_system.py`:**
- Presiona `Ctrl + C` en la terminal donde se ejecutó
- El script cerrará automáticamente ambos procesos (backend y frontend)

**Si ejecutaste manualmente:**

**Terminal 1 (Backend):**
- Presiona `Ctrl + C` para detener el servidor FastAPI

**Terminal 2 (Frontend):**
- Presiona `Ctrl + C` para detener el servidor Vite

**Si los procesos no se cierran correctamente:**

**Windows PowerShell:**
```powershell
# Cerrar procesos de Python (Backend)
Get-Process python | Where-Object {$_.Path -like "*ARQUITECTURA MULTI-ETAPA*"} | Stop-Process -Force

# Cerrar procesos de Node (Frontend)
Get-Process node | Stop-Process -Force
```

**O cerrar por puerto:**
```powershell
# Cerrar proceso en puerto 8000 (Backend)
netstat -ano | findstr :8000
# Usa el PID mostrado y ejecuta:
taskkill /PID <PID> /F

# Cerrar proceso en puerto 5173 (Frontend)
netstat -ano | findstr :5173
# Usa el PID mostrado y ejecuta:
taskkill /PID <PID> /F
```

**Desactivar entorno virtual:**
```powershell
deactivate
```

### Verificación de Estado

```powershell
# Verificar si el backend está corriendo
netstat -ano | findstr :8000

# Verificar si el frontend está corriendo
netstat -ano | findstr :5173
```

---

## 📋 Resumen de Comandos Esenciales

| Acción | Comando |
|--------|---------|
| **Crear entorno virtual** | `python -m venv .venv` |
| **Activar entorno virtual** | `.venv\Scripts\Activate` |
| **Desactivar entorno virtual** | `deactivate` |
| **Instalar dependencias Python** | `pip install -r requirements.txt` |
| **Instalar dependencias Frontend** | `cd frontend && npm install` |
| **Ejecutar sistema completo** | `python run_system.py` |
| **Cerrar sistema** | `Ctrl + C` (en la terminal de ejecución) |
| **Cerrar procesos forzadamente** | Ver sección "Cerrar el Sistema" arriba |
