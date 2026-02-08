import cv2
import mediapipe as mp
import numpy as np
from reproductor_notas import SoundPlayer

# Notas asignadas a las yemas de los dedos
NOTAS_MANO_IZQUIERDA = ['C4', 'D4', 'E4', 'F4', 'G4']
NOTAS_MANO_DERECHA = ['A4', 'B4', 'C5', 'D5', 'E5']
NOTAS = NOTAS_MANO_IZQUIERDA + NOTAS_MANO_DERECHA

# Configuración de la cámara web
camara = cv2.VideoCapture(0)
camara.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camara.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Seguimiento de manos con MediaPipe
mp_manos = mp.solutions.hands
manos = mp_manos.Hands(
    min_detection_confidence=0.8,
    min_tracking_confidence=0.8
)

# Reproductor de sonido
reproductor = SoundPlayer(NOTAS)

# Configuración de detección de pulsación
UMBRAL_PRESION = 10
velocidad_umbral_bajada = 5
velocidad_umbral_subida = -3

dedo_presionado = {i: False for i in range(10)}
posiciones_previas = [None] * 10
velocidades_actuales = [0] * 10
notas_presionadas = []

borde_escritorio_y = None

# Suavizado exponencial
def suavizar_posicion(actual, previa, alpha=0.3):
    if previa is None:
        return actual
    return tuple(alpha * a + (1 - alpha) * p for a, p in zip(actual, previa))

# Detección del borde del escritorio
def detectar_borde_escritorio(frame):
    gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    bordes = cv2.Canny(gris, 50, 150)
    lineas = cv2.HoughLinesP(
        bordes, 1, np.pi / 180,
        100, minLineLength=100, maxLineGap=10
    )

    if lineas is not None:
        for linea in lineas:
            x1, y1, x2, y2 = linea[0]
            if abs(y1 - y2) < 5:
                return (y1 + y2) // 2
    return None

# Cálculo de velocidad
def calcular_velocidad(actual, previa):
    if actual is None or previa is None:
        return 0
    return actual[1] - previa[1]

# Bucle principal
while True:
    ret, frame = camara.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)

    if borde_escritorio_y is None:
        borde_escritorio_y = detectar_borde_escritorio(frame)

    if borde_escritorio_y is None:
        cv2.putText(
            frame,
            "No se detecta el escritorio",
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 0, 255),
            2
        )
        cv2.imshow("Piano Virtual", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        continue

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    resultados = manos.process(frame_rgb)

    if resultados.multi_hand_landmarks:
        for landmarks in resultados.multi_hand_landmarks:
            alto, ancho, _ = frame.shape

            indices_dedos = [
                mp_manos.HandLandmark.THUMB_TIP,
                mp_manos.HandLandmark.INDEX_FINGER_TIP,
                mp_manos.HandLandmark.MIDDLE_FINGER_TIP,
                mp_manos.HandLandmark.RING_FINGER_TIP,
                mp_manos.HandLandmark.PINKY_TIP,
            ]

            yemas = []
            for idx in indices_dedos:
                lm = landmarks.landmark[idx]
                yemas.append((int(lm.x * ancho), int(lm.y * alto)))

            for i, pos in enumerate(yemas):
                pos_suave = suavizar_posicion(pos, posiciones_previas[i])
                velocidad = calcular_velocidad(pos_suave, posiciones_previas[i])

                posiciones_previas[i] = pos_suave
                velocidades_actuales[i] = velocidad

                nota = NOTAS[i]

                if velocidad > velocidad_umbral_bajada and not dedo_presionado[i]:
                    dedo_presionado[i] = True
                    if nota not in notas_presionadas:
                        notas_presionadas.append(nota)
                    reproductor.play_note_by_index(i)

                elif velocidad < velocidad_umbral_subida:
                    dedo_presionado[i] = False
                    if nota in notas_presionadas:
                        notas_presionadas.remove(nota)

                color = (0, 255, 0) if dedo_presionado[i] else (0, 0, 255)
                cv2.circle(frame, pos_suave, 10, color, -1)
                cv2.putText(
                    frame,
                    nota,
                    (pos_suave[0] + 10, pos_suave[1] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    color,
                    2
                )

    cv2.line(
        frame,
        (0, borde_escritorio_y),
        (frame.shape[1], borde_escritorio_y),
        (255, 255, 0),
        2
    )

    cv2.imshow("Piano Virtual Refinado", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

camara.release()
cv2.destroyAllWindows()
