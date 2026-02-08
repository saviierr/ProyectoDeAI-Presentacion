import cv2
import numpy as np
import json

# Configuración de la cámara web
camara = cv2.VideoCapture(0)
camara.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camara.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

FRAMES_CALIBRACION = 100
contador_calibracion = 0
posiciones_borde = []  # Almacena coordenadas Y detectadas del borde

print("Calibración del borde del escritorio: Asegúrese de que solo el borde del escritorio sea visible.")

while True:
    ret, frame = camara.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)

    gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    bordes = cv2.Canny(gris, 50, 150)

    lineas = cv2.HoughLinesP(bordes, 1, np.pi / 180, 100, minLineLength=100, maxLineGap=10)

    if lineas is not None:
        for linea in lineas:
            x1, y1, x2, y2 = linea[0]
            if abs(y1 - y2) < 5:
                posiciones_borde.append((y1 + y2) // 2)
                cv2.line(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)

    contador_calibracion += 1
    if contador_calibracion >= FRAMES_CALIBRACION:
        break

    cv2.putText(frame, "Calibrando borde del escritorio...", (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    cv2.imshow("Calibración de Borde", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

camara.release()
cv2.destroyAllWindows()

if posiciones_borde:
    borde_y = int(np.median(posiciones_borde))
    print(f"Borde del escritorio detectado en Y = {borde_y}")

    with open("desk_edge_calibration.json", "w") as archivo:
        json.dump({"edge_y": borde_y}, archivo)

    print("Calibración guardada en 'desk_edge_calibration.json'.")
else:
    print("No se pudo detectar el borde del escritorio.")
