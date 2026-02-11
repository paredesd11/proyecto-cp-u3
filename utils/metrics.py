import numpy as np
from scipy.spatial import distance as dist

def calculate_ear(eye_landmarks):
    """
    Calcula la Relación de Aspecto del Ojo (EAR) para un conjunto dado de landmarks oculares.
    EAR = (|p2-p6| + |p3-p5|) / (2 * |p1-p4|)
    """
    # Vertical distances
    A = dist.euclidean(eye_landmarks[1], eye_landmarks[5])
    B = dist.euclidean(eye_landmarks[2], eye_landmarks[4])

    # Horizontal distance
    C = dist.euclidean(eye_landmarks[0], eye_landmarks[3])

    if C == 0:
        return 0.0

    ear = (A + B) / (2.0 * C)
    return ear

def get_iris_position(iris_center, eye_landmarks):
    """
    Calcula la posición relativa del iris dentro del ojo.
    Retorna una proporción (0.0 - 1.0) donde 0.5 es el centro.
    """
    # Eye corners
    p1 = eye_landmarks[0] # Left corner
    p4 = eye_landmarks[3] # Right corner
    
    eye_width = dist.euclidean(p1, p4)
    
    if eye_width == 0:
        return 0.5
        
    # Distance from left corner to iris center
    dist_to_center = dist.euclidean(p1, iris_center)
    
    ratio = dist_to_center / eye_width
    return ratio
