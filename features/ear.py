
from scipy.spatial import distance as dist
import numpy as np

def calculate_ear(eye_points):
    """
    Calcula la Relación de Aspecto del Ojo (EAR) para un conjunto dado de landmarks oculares.
    eye_points: lista de coordenadas (x, y).
    """
    # Vertical distances
    A = dist.euclidean(eye_points[1], eye_points[5])
    B = dist.euclidean(eye_points[2], eye_points[4])
    
    # Horizontal distance
    C = dist.euclidean(eye_points[0], eye_points[3])
    
    if C == 0:
        return 0.0

    ear = (A + B) / (2.0 * C)
    return ear
