import cv2
import time
import base64
import asyncio
import uvicorn
import numpy as np
import multiprocessing
import json
import os
import traceback
from fastapi import FastAPI, WebSocket, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from capture.video_stream import VideoStream
# We import FaceMeshProcessor inside the process/function or wrap it to handle import errors
from utils.metrics import calculate_ear
import backend.auth as auth
import warnings

# Suppress warnings for cleaner output
warnings.filterwarnings("ignore", category=UserWarning, module="sklearn")
warnings.filterwarnings("ignore", category=UserWarning, module="google.protobuf")

# Global State for Session Management
manager = None
frame_queue = None
result_queue = None
stop_event = None
active_session = None

# Data Models
class AuthRequest(BaseModel):
    username: str
    password: str

class SessionEndRequest(BaseModel):
    username: str

class RatingRequest(BaseModel):
    username: str
    rating: int  # 1-5 stars
    comment: str = ""

# 0. Capture Process
def capture_process(frame_queue, stop_event):
    print("[CAPTURA] Iniciando cámara...")
    vs = VideoStream().start()
    time.sleep(2.0) # Calentamiento
    print("[CAPTURA] Cámara lista.")
    while not stop_event.is_set():
        if vs.grabbed:
            frame = vs.read()
            if frame is not None:
                if not frame_queue.empty():
                    try:
                        frame_queue.get_nowait()
                    except:
                        pass
                try:
                    frame_queue.put((frame, time.time()))
                except Exception as e:
                    # Si el manager se cierra, esto fallará. Es normal al cerrar.
                    # print(f"[CAPTURA] Nota: Cola cerrada o error de conexión: {e}")
                    break
        time.sleep(0.01)
    vs.stop()
    print("[CAPTURA] Detenido.")

# 1. Processing Process
def processing_process(input_queue, result_queue, stop_event):
    print("[PROCESAMIENTO] Inicializando...")
    processor = None
    use_ai = True
    
    try:
        import mediapipe as mp
        print("[PROCESAMIENTO] MediaPipe importado exitosamente.")
        from preprocessing.face_process import FaceMeshProcessor
        # Usar configuración más robusta
        processor = FaceMeshProcessor(min_detection_confidence=0.5, min_tracking_confidence=0.5)
        print("[PROCESAMIENTO] Procesador IA cargado exitosamente.")
        use_ai = True
    except ImportError as e:
        print(f"[PROCESAMIENTO] Error de Importación: {e}")
        print("[PROCESAMIENTO] Por favor instale mediapipe: pip install mediapipe")
        use_ai = False
    except Exception as e:
        print(f"[PROCESAMIENTO] ERROR CRÍTICO: No se pudo cargar el Procesador IA.")
        print(f"[PROCESAMIENTO] Detalles del error: {e}")
        traceback.print_exc()
        use_ai = False
    
    
    # Inicializar clasificador ML (OBLIGATORIO)
    try:
        import sys
        sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
        from ml_system.ml_classifier import MLClassifier
        
        ml_classifier = MLClassifier()
        
        if not ml_classifier.available:
            print("\n" + "="*70)
            print("   ⚠️  ERROR: MODELO ML NO ENCONTRADO")
            print("="*70)
            print("\n   El sistema requiere un modelo ML entrenado para funcionar.")
            print("\n   Por favor, sigue estos pasos:")
            print("   1. Ejecuta: python run_ml_system.py")
            print("   2. Login con admin / admin123")
            print("   3. Captura 30-50 fotos de cada estado (ATENTO, DORMIDO, DISTRAIDO)")
            print("   4. Haz click en 'Entrenar Modelo'")
            print("   5. Espera a que termine el entrenamiento")
            print("   6. Luego ejecuta: python run_system.py")
            print("\n" + "="*70 + "\n")
            return  # Terminar proceso si no hay modelo
        
        print("[PROCESAMIENTO] ✓ Modelo ML cargado exitosamente.")
        state_classifier = ml_classifier
    except Exception as e:
        print(f"\n[PROCESAMIENTO] ERROR CRÍTICO: No se pudo cargar el clasificador ML.")
        print(f"Detalles: {e}")
        print("\nPor favor entrena el modelo primero: python run_ml_system.py")
        traceback.print_exc()
        return

    # Setup Data Logging
    log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    # Session Variables
    current_user = "Unknown"
    session_start_time = None
    csv_file = None
    csv_writer = None
    
    # Imports funcionales
    from utils.metrics import calculate_ear, get_iris_position

    while not stop_event.is_set():
        if not input_queue.empty():
            data = input_queue.get()
            
            # Handle Administrative Messages
            if isinstance(data, dict):
                # ... (código existente para START/END SESSION) ...
                if data.get("type") == "START_SESSION":
                    import csv
                    import datetime
                    current_user = data.get("username", "User")
                    session_start_time = datetime.datetime.now()
                    timestamp_str = session_start_time.strftime("%Y%m%d_%H%M%S")
                    csv_filename = os.path.join(log_dir, f"session_{timestamp_str}_{current_user}.csv")
                    csv_file = open(csv_filename, mode='w', newline='', encoding='utf-8')
                    csv_writer = csv.writer(csv_file)
                    csv_writer.writerow(["Timestamp", "EAR_Left", "EAR_Right", "EAR_Avg", "Status", "GazeScore"])
                    print(f"[PROCESAMIENTO] Sesión iniciada: {current_user}")
                elif data.get("type") == "END_SESSION":
                    if csv_file:
                        csv_file.close()
                        csv_file = None
                        print(f"[PROCESAMIENTO] Sesión finalizada: {current_user}")
                    current_user = "Unknown"
                    # El modelo ML no requiere reset de buffer
                    continue

            # Handle Video Frame
            elif isinstance(data, tuple):
                frame, capture_time = data
                
                status = "DISTRAIDO" 
                ear_avg = 0.0
                ear_left = 0.0
                ear_right = 0.0
                gaze_score = 0.0 # 0.0 = Distraído, 1.0 = Atento
                results = None

                # Only run AI if loaded successfully
                if use_ai and processor:
                    try:
                        # Ensure frame is valid
                        if frame is None or frame.size == 0:
                            status = "DISTRAIDO"
                        else:
                            results = processor.process(frame)
                            
                            if results and results.get("landmarks"):
                                landmarks = results["landmarks"].landmark
                                h, w, _ = frame.shape
                                
                                # MediaPipe Face Mesh eye landmarks
                                left_eye = np.array([
                                    (landmarks[33].x * w, landmarks[33].y * h),
                                    (landmarks[159].x * w, landmarks[159].y * h),
                                    (landmarks[158].x * w, landmarks[158].y * h),
                                    (landmarks[133].x * w, landmarks[133].y * h),
                                    (landmarks[153].x * w, landmarks[153].y * h),
                                    (landmarks[144].x * w, landmarks[144].y * h)
                                ])
                                right_eye = np.array([
                                    (landmarks[362].x * w, landmarks[362].y * h),
                                    (landmarks[386].x * w, landmarks[386].y * h),
                                    (landmarks[385].x * w, landmarks[385].y * h),
                                    (landmarks[263].x * w, landmarks[263].y * h),
                                    (landmarks[373].x * w, landmarks[373].y * h),
                                    (landmarks[380].x * w, landmarks[380].y * h)
                                ])
                                
                                # Calcular EAR
                                ear_left = calculate_ear(left_eye)
                                ear_right = calculate_ear(right_eye)
                                ear_avg = (ear_left + ear_right) / 2.0
                                
                                # Calcular Gaze (Mirada)
                                # Iris indices: Left: 468, Right: 473
                                left_iris = np.array([(landmarks[468].x * w, landmarks[468].y * h)])
                                right_iris = np.array([(landmarks[473].x * w, landmarks[473].y * h)])
                                
                                # Posición relativa del iris (0.0 - 1.0)
                                # Usamos métrica simplificada de utils si existe, o cálculo directo
                                # Por ahora, simulación simple basada en orientación de la cabeza si iris falla
                                # Pero intentemos get_iris_position si es posible
                                try:
                                    pos_left = get_iris_position(left_iris[0], left_eye)
                                    pos_right = get_iris_position(right_iris[0], right_eye)
                                    avg_pos = (pos_left + pos_right) / 2.0
                                    
                                    # Rango más estricto para detección casi inmediata de distracción
                                    # Si está entre 0.42 y 0.58, consideramos que mira a pantalla
                                    if 0.42 <= avg_pos <= 0.58:
                                        gaze_score = 1.0
                                    else:
                                        gaze_score = 0.2  # Distraído (valor bajo para detección rápida)
                                    
                                    # Logging HABILITADO temporalmente para debugging
                                    # print(f"[GAZE] L:{pos_left:.2f} R:{pos_right:.2f} Avg:{avg_pos:.2f} Score:{gaze_score}")
                                except Exception as e:
                                    # Fallback: Si hay rostro detectado, asumir atento
                                    gaze_score = 1.0
                                    pass  # Silenciar error de gaze fallback
                                
                                # Actualizar Clasificador Temporal
                                if state_classifier:
                                    # Usar modelo ML para predecir
                                    features = [ear_left, ear_right, ear_avg, gaze_score]
                                    status = state_classifier.predict(features)
                                    
                                    # [HEURISTIC] Override ML si los ojos están claramente cerrados
                                    # Ajustado a 0.25 basado en logs del usuario (valores vistos: 0.21-0.24)
                                    if ear_avg < 0.25:
                                        status = "DORMIDO"
                                
                                    # DEBUG DESACTIVADO PARA LIMPIEZA
                                    # print(f"[STATUS] EAR:{ear_avg:.3f} Gaze:{gaze_score:.2f} => {status}")
                                else:
                                    # No debería llegar aquí ya que el proceso termina si no hay modelo
                                    status = "ERROR"
                                    print("[ERROR] No hay clasificador ML disponible")
                                
                                # Dibujar
                                # DESACTIVADO: No dibujar landmarks en el rostro
                                # try:
                                #     processor.draw_landmarks(frame, results)
                                # except: pass

                            else:
                                # No face by MediaPipe
                                # Fallback Haar
                                face_detected_haar = False
                                if use_ai:
                                    try:
                                        # Inicializar cascade (lazy)
                                        if not hasattr(processing_process, "face_cascade"):
                                            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
                                            processing_process.face_cascade = cv2.CascadeClassifier(cascade_path)
                                        
                                        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                                        gray = cv2.equalizeHist(gray)
                                        faces = processing_process.face_cascade.detectMultiScale(gray, 1.1, 4, minSize=(30, 30))
                                        
                                        if len(faces) > 0:
                                            face_detected_haar = True
                                            for (x,y,w,h) in faces:
                                                cv2.rectangle(frame,(x,y),(x+w,y+h),(255,0,0),2)
                                                cv2.putText(frame, "F-BACKUP", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,0,0), 1)
                                    except: pass

                                if face_detected_haar:
                                    # Si hay cara por Haar, forzamos actualización del buffer con valores "seguros"
                                    # para evitar que el buffer se llene de ceros y marque DORMIDO
                                    if state_classifier:
                                        # state_classifier.update(0.3, 1.0) # LEGACY
                                        # status = state_classifier.classify() # LEGACY
                                        
                                        # Usar predicción con valores simulados (Ojos abiertos, Atento)
                                        dummy_features = [0.3, 0.3, 0.3, 1.0] 
                                        status = state_classifier.predict(dummy_features)
                                        
                                        if status == "DORMIDO": status = "ATENTO" # Override si el buffer tenía basura
                                    else:
                                        status = "ATENTO"
                                else:
                                    status = "DISTRAIDO"
                                    # No actualizamos buffer o lo reiniciamos?
                                    # Si no hay cara, mejor no meter ruido al buffer o meter (0,0)?
                                    # Si metemos (0,0) contará como dormido/distraído.
                                    # El usuario quiere: Distraído si mira fuera.
                                    # No face es lo máximo de "mira fuera".
                                    if state_classifier:
                                         # state_classifier.update(0.0, 0.0) # LEGACY - REMOVED
                                         pass
                        
                    except Exception as e:
                        print(f"[PROCESAMIENTO] Error IA: {e}")
                        traceback.print_exc()
                        status = "DISTRAIDO"
                        ear_avg = 0.0


                # Metrics Logging
                import datetime
                if csv_file:
                    try:
                        csv_writer.writerow([
                            datetime.datetime.now().isoformat(), 
                            f"{ear_left:.2f}", 
                            f"{ear_right:.2f}",
                            f"{ear_avg:.2f}", 
                            status
                        ])
                    except Exception as e:
                        print(f"[PROCESSING] CSV Write Error: {e}")
                        pass

                # DEBUG: Print status every 30 frames
                # if int(time.time() * 10) % 30 == 0:
                #    print(f"Status: {status}, EAR: {ear_avg:.2f}, AI: {use_ai}, Faces(Haar): {face_detected_haar if 'face_detected_haar' in locals() else 'N/A'}")

                # Visuals
                color = (0, 255, 0)
                if status == "DORMIDO": color = (0, 0, 255)
                if status == "DISTRAIDO": color = (0, 255, 255)
                if status == "ERROR IA": color = (0, 0, 255)
                
                # Force draw status on frame for debugging
                cv2.putText(frame, f"S: {status}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                cv2.putText(frame, f"EAR: {ear_avg:.2f}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                if status != "ERROR IA":
                    # cv2.putText(frame, f"ESTADO: {status}", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 2)
                    pass
                
                # Encode
                _, buffer = cv2.imencode('.jpg', frame)
                frame_base64 = base64.b64encode(buffer).decode('utf-8')
                
                result_data = {
                    "status": status,
                    "ear": f"{ear_avg:.2f}", 
                    "frame": frame_base64,
                    "user": current_user
                }
                
                if not result_queue.empty():
                    try: result_queue.get_nowait()
                    except: pass
                try:
                    result_queue.put(result_data)
                except Exception as e:
                    # Normal al cerrar
                    break
            
        time.sleep(0.005)

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    global p_capture, p_process, manager, frame_queue, result_queue, stop_event
    
    manager = multiprocessing.Manager()
    frame_queue = manager.Queue(maxsize=1) # Reduced size to prevent lag
    result_queue = manager.Queue(maxsize=1)
    stop_event = multiprocessing.Event()
    
    p_capture = multiprocessing.Process(target=capture_process, args=(frame_queue, stop_event))
    p_process = multiprocessing.Process(target=processing_process, args=(frame_queue, result_queue, stop_event))
    
    p_capture.start()
    p_process.start()
    
    yield
    
    if stop_event: stop_event.set()
    if p_capture: p_capture.join()
    if p_process: p_process.join()

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/register")
async def register(data: AuthRequest):
    try:
        success, message = auth.register_user(data.username, data.password)
        if not success:
            raise HTTPException(status_code=400, detail=message)
        return {"message": message}
    except Exception as e:
        print(f"[API] Register error: {e}")
        raise HTTPException(status_code=500, detail=f"Error al registrar usuario: {str(e)}")

@app.post("/api/login")
async def login(data: AuthRequest):
    try:
        success, message = auth.authenticate_user(data.username, data.password)
        if not success:
            raise HTTPException(status_code=401, detail=message)

        # Ensure frame_queue is initialized before using it
        if frame_queue is None:
            print("[API] Advertencia: frame_queue no inicializada aún")
            return {"message": f"Sesión iniciada para {data.username}", "warning": "Cola de procesamiento no lista"}
        
        try:
            frame_queue.put({"type": "START_SESSION", "username": data.username})
        except Exception as queue_error:
            print(f"[API] Error de cola: {queue_error}")
            # Continue anyway, session can start without queue
            
        return {"message": f"Sesión iniciada para {data.username}"}
    except HTTPException:
        raise
    except Exception as e:
        print(f"[API] Error de inicio de sesión: {e}")
        raise HTTPException(status_code=500, detail=f"Error al iniciar sesión: {str(e)}")

@app.post("/api/session/end")
async def end_session(data: SessionEndRequest):
    frame_queue.put({"type": "END_SESSION", "username": data.username})
    return {"message": "Sesión finalizada"}

@app.post("/api/session/rating")
async def save_rating(data: RatingRequest):
    """Guardar calificación de usuario en archivo CSV en directorio logs"""
    import datetime
    import csv
    
    log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    # Generar número de reporte basado en timestamp
    timestamp = datetime.datetime.now()
    report_number = timestamp.strftime("%Y%m%d%H%M%S")
    report_id = f"reporte#{report_number}"
    
    # Archivo CSV para calificaciones (modo append para mantener todas en un archivo)
    ratings_csv = os.path.join(log_dir, "ratings.csv")
    file_exists = os.path.exists(ratings_csv)
    
    # Agregar al archivo CSV
    with open(ratings_csv, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        # Escribir encabezado si el archivo es nuevo
        if not file_exists:
            writer.writerow(["ID", "Nombre_Usuario", "Calificacion"])
        
        # Escribir datos de calificación
        writer.writerow([
            report_id,
            data.username,
            data.rating
        ])
    
    return {
        "message": "Calificación guardada exitosamente",
        "report_number": report_id
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            if not result_queue.empty():
                data = result_queue.get()
                await websocket.send_json(data)
            await asyncio.sleep(0.01)
    except Exception as e:
        print(f"Error de WebSocket: {e}")
    finally:
        await websocket.close()

if __name__ == "__main__":
    multiprocessing.freeze_support()
    uvicorn.run(app, host="0.0.0.0", port=8000)
