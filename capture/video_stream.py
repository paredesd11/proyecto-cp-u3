
import cv2
import threading
import time

class VideoStream:
    def __init__(self, src=0):
        print(f"[VideoStream] Inicializando con src={src}...")
        self.stream = cv2.VideoCapture(src)
        self.lock = threading.Lock()
        self.stopped = False
        self.grabbed = False
        self.frame = None

        if not self.stream.isOpened():
            print("[VideoStream] ERROR: ¡No se pudo abrir la fuente de video!")
            self.stopped = True
            return

        self.stream.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M', 'J', 'P', 'G'))
        self.stream.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.stream.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        (self.grabbed, self.frame) = self.stream.read()
        if not self.grabbed:
            print("[VideoStream] ADVERTENCIA: ¡No se pudo leer el primer frame!")
        else:
            print("[VideoStream] Primer frame leído exitosamente.")

    def start(self):
        t = threading.Thread(target=self.update, args=())
        t.daemon = True
        t.start()
        return self

    def update(self):
        while True:
            if self.stopped:
                return
            
            (grabbed, frame) = self.stream.read()
            if not grabbed:
                print("[VideoStream] ERROR: ¡Fallo al capturar frame en el bucle de actualización!")
                self.stopped = True
                return
            with self.lock:
                self.grabbed = grabbed
                self.frame = frame
            
            # Small sleep to prevent CPU hogging if camera is slow
            time.sleep(0.005)

    def read(self):
        with self.lock:
            return self.frame.copy() if self.frame is not None else None

    def stop(self):
        self.stopped = True
        self.stream.release()
