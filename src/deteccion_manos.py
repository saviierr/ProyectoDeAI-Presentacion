import mediapipe as mp
import cv2
import numpy as np
from collections import deque

class HandTrackerOptimized:
    def __init__(self, max_hands=2, model_complexity=1):
        self.modulo_manos = mp.solutions.hands
        self.manos = self.modulo_manos.Hands(
            static_image_mode=False,
            model_complexity=model_complexity,
            max_num_hands=max_hands,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        
        # Buffer pequeño para suavizado ligero
        self.position_buffers = {}
        self.buffer_size = 3

    def get_all_fingertips(self, frame):
        """
        Retorna información de manos con suavizado ligero
        """
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        resultados = self.manos.process(frame_rgb)

        datos_manos = []
        h, w, _ = frame.shape

        if resultados.multi_hand_landmarks and resultados.multi_handedness:
            for landmarks_mano, handedness in zip(resultados.multi_hand_landmarks,
                                                  resultados.multi_handedness):
                etiqueta_mano = handedness.classification[0].label.lower()

                indices_yemas = [
                    self.modulo_manos.HandLandmark.THUMB_TIP,
                    self.modulo_manos.HandLandmark.INDEX_FINGER_TIP,
                    self.modulo_manos.HandLandmark.MIDDLE_FINGER_TIP,
                    self.modulo_manos.HandLandmark.RING_FINGER_TIP,
                    self.modulo_manos.HandLandmark.PINKY_TIP,
                ]

                yemas_3d = []
                for finger_idx, idx in enumerate(indices_yemas):
                    lm = landmarks_mano.landmark[idx]
                    fx, fy, fz = lm.x * w, lm.y * h, lm.z
                    
                    key = f"{etiqueta_mano}_{finger_idx}"
                    
                    # Buffer simple
                    if key not in self.position_buffers:
                        self.position_buffers[key] = deque(maxlen=self.buffer_size)
                    
                    self.position_buffers[key].append((fx, fy, fz))
                    
                    # Suavizado simple: promedio de últimas 3 posiciones
                    positions = list(self.position_buffers[key])
                    fx = sum(p[0] for p in positions) / len(positions)
                    fy = sum(p[1] for p in positions) / len(positions)
                    fz = sum(p[2] for p in positions) / len(positions)
                    
                    yemas_3d.append((fx, fy, fz))

                datos_manos.append({
                    'hand': etiqueta_mano,
                    'fingertips_3d': yemas_3d,
                })

        return datos_manos