import cv2
import json
from deteccion_manos import HandTrackerOptimized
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
        print(f"Borde cargado: {borde_y}")
except FileNotFoundError:
    print("Calibración no encontrada")
    borde_y = 380

# Configuración de la cámara
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

# Rastreador de manos y reproductor
hand_tracker = HandTrackerOptimized(max_hands=2, model_complexity=1)
player = SoundPlayer(NOTES)

PRESS_THRESHOLD = 8
dedo_presionado = {i: False for i in range(10)}
cooldown = {i: 0 for i in range(10)}

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)

    # Detectar manos
    manos_detectadas = hand_tracker.get_all_fingertips(frame)
    
    if manos_detectadas:
        manos_detectadas.sort(key=lambda h: 0 if h['hand'] == 'left' else 1)

    # Organizar dedos (izquierda primero, luego derecha)
    dedos_ordenados = []
    for mano in manos_detectadas:
        dedos_ordenados.extend(mano['fingertips_3d'])

    while len(dedos_ordenados) < 10:
        dedos_ordenados.append(None)
    dedos_ordenados = dedos_ordenados[:10]

    # Procesar cada dedo
    for i, posicion in enumerate(dedos_ordenados):
        
        # Decrementar cooldown
        if cooldown[i] > 0:
            cooldown[i] -= 1
        
        if posicion is None:
            dedo_presionado[i] = False
            continue

        x, y, z = posicion
        distancia = abs(y - borde_y)

        # Detectar presión simple
        if distancia <= PRESS_THRESHOLD and not dedo_presionado[i] and cooldown[i] == 0:
            dedo_presionado[i] = True
            cooldown[i] = 5
            player.play_note_by_index(i)
            
        # Soltar
        elif distancia > PRESS_THRESHOLD + 5:
            dedo_presionado[i] = False

        # Dibujar
        color = (0, 255, 0) if dedo_presionado[i] else (0, 0, 255)
        cv2.circle(frame, (int(x), int(y)), 10, color, -1)
        cv2.putText(frame, NOTES[i], (int(x) + 10, int(y) - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

    # Línea del escritorio
    cv2.line(frame, (0, borde_y), (frame.shape[1], borde_y), (255, 255, 0), 2)

    cv2.imshow("Piano Virtual", frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()