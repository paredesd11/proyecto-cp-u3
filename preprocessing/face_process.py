import cv2
import mediapipe as mp
import numpy as np

class FaceMeshProcessor:
    def __init__(self, min_detection_confidence=0.25, min_tracking_confidence=0.25):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True, # Critical for Iris landmarks
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
            static_image_mode=False  # For video stream
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        print(f"[FaceProcessor] Inicializado usando MediaPipe Face Mesh (detección: {min_detection_confidence}, seguimiento: {min_tracking_confidence})")

    def process(self, frame):
        """
        Procesa el frame usando MediaPipe Face Mesh.
        Retorna landmarks si se detecta un rostro.
        """
        if frame is None:
            return None
            
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb_frame.flags.writeable = False
        
        results = self.face_mesh.process(rgb_frame)
        
        rgb_frame.flags.writeable = True
        
        if results.multi_face_landmarks:
            landmarks = results.multi_face_landmarks[0]
            return {
                "landmarks": landmarks,
                "type": "mediapipe_mesh"
            }
            
        return None

    def draw_landmarks(self, frame, result):
        if result and result.get("type") == "mediapipe_mesh":
            landmarks = result["landmarks"]
            
            # Draw mesh
            try:
                self.mp_drawing.draw_landmarks(
                    image=frame,
                    landmark_list=landmarks,
                    connections=self.mp_face_mesh.FACEMESH_TESSELATION,
                    landmark_drawing_spec=None,
                    connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_tesselation_style()
                )
                
                # Draw contours (eyes, lips, etc.)
                self.mp_drawing.draw_landmarks(
                    image=frame,
                    landmark_list=landmarks,
                    connections=self.mp_face_mesh.FACEMESH_CONTOURS,
                    landmark_drawing_spec=None,
                    connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_contours_style()
                )
                
                # Draw irises
                self.mp_drawing.draw_landmarks(
                    image=frame,
                    landmark_list=landmarks,
                    connections=self.mp_face_mesh.FACEMESH_IRISES,
                    landmark_drawing_spec=None,
                    connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_iris_connections_style()
                )
            except Exception as e:
                print(f"[FaceProcessor] Error dibujando: {e}")
