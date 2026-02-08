import cv2
import json
from deteccion_manos import HandTracker
from reproductor_notas import SoundPlayer

# Notas asignadas a los dedos
LEFT_HAND_NOTES = ['C4', 'D4', 'E4', 'F4', 'G4']
RIGHT_HAND_NOTES = ['A4', 'B4', 'C5', 'D5', 'E5']
NOTES = LEFT_HAND_NOTES + RIGHT_HAND_NOTES

# Cargar calibración del borde del escritorio
try:
    with open("desk_edge_calibration.json", "r") as archivo:
        datos_borde = json.load(archivo)
        borde_y = datos_borde["edge_y"]
        print(f"Borde del escritorio cargado: {borde_y}")
except FileNotFoundError:
    print("Archivo de calibración no encontrado. Ejecute 'desk_edge_calibration.py' primero.")
    exit(1)

# Configuración de la cámara
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Rastreador de manos y reproductor de sonido
hand_tracker = HandTracker(max_hands=2, model_complexity=1)
player = SoundPlayer(NOTES)

PRESS_THRESHOLD = 5
dedo_presionado = {i: False for i in range(10)}

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)

    manos_detectadas = hand_tracker.get_all_fingertips(frame)
    if manos_detectadas:
        manos_detectadas.sort(key=lambda h: 0 if h['hand'] == 'left' else 1)

    dedos_ordenados = []
    for mano in manos_detectadas:
        dedos_2d = [p[:2] for p in mano['fingertips_3d']]
        dedos_ordenados.extend(dedos_2d)

    while len(dedos_ordenados) < 10:
        dedos_ordenados.append(None)
    dedos_ordenados = dedos_ordenados[:10]

    for i, posicion in enumerate(dedos_ordenados):
        if posicion is None:
            dedo_presionado[i] = False
            continue

        distancia = abs(posicion[1] - borde_y)

        if distancia <= PRESS_THRESHOLD and not dedo_presionado[i]:
            dedo_presionado[i] = True
            player.play_note_by_index(i)
        elif distancia > PRESS_THRESHOLD:
            dedo_presionado[i] = False

    for i, posicion in enumerate(dedos_ordenados):
        if posicion is not None:
            color = (0, 255, 0) if dedo_presionado[i] else (0, 0, 255)
            cv2.circle(frame, (int(posicion[0]), int(posicion[1])), 10, color, -1)

    cv2.line(frame, (0, borde_y), (frame.shape[1], borde_y), (255, 255, 0), 2)

    cv2.putText(frame, "Piano Virtual - Borde del Escritorio",
                (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    cv2.imshow("Virtual Piano", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
