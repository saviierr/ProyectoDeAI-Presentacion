import streamlit as st
import cv2
import json
import time

from src.deteccion_manos import HandTrackerOptimized
from src.reproductor_notas import SoundPlayer

st.set_page_config(
    page_title="Piano Virtual Pro",
    page_icon="🎹",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    /* CSS LIMPIO - FLUJO NORMAL DE STREAMLIT */
    
    /* Fondo de la aplicación */
    .stApp { 
        min-height: 100vh;
        background-color: #0e1117;
}
    }
    
    /* Contenedor principal - flujo normal */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
        max-width: 100%;
    }

    /* Imagen de la cámara - centrada y responsive */
    [data-testid="stImage"] img {
        max-width: 100%;
        height: auto;
        display: block;
        margin: 0 auto;
    }
    
    /* Ocultar elementos de Streamlit innecesarios */
    header {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Título compacto */
    h1 {
        font-size: 1.8rem;
        text-align: center;
        margin-bottom: 1rem;
        color: #ddd;
    }
    /* Estilos para la Barra Tutor Compacta */
    .tutor-bar {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important; /* FORZAR NO WRAP */
        align-items: center;
        justify-content: flex-start;
        gap: 15px;
        padding: 5px 20px; /* Reducir padding vertical */
        height: 80px !important;  /* Altura fija estricta */
        min-height: 80px !important;
        max-height: 80px !important;
        width: 100%;
        border-radius: 20px;
        margin-bottom: 20px;
        overflow-x: auto;
        overflow-y: hidden !important; /* PROHIBIR SCROLL VERTICAL */
        white-space: nowrap !important;
        background: rgba(30, 30, 46, 0.95);
        scrollbar-width: thin;
        box-shadow: 0 4px 10px rgba(0,0,0,0.3);
    }
    
    .tutor-note-item {
        display: inline-flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        width: 50px;
        height: 60px;
        border-radius: 10px;
        background-color: #2c2c3e;
        color: #888;
        font-weight: bold;
        transition: all 0.3s ease;
        border: 2px solid transparent;
        flex-shrink: 0;
    }

    .tutor-note-active {
        background-color: #3498db;
        color: white;
        transform: scale(1.15);
        border: 2px solid white;
        box-shadow: 0 0 10px rgba(52, 152, 219, 0.6);
        z-index: 10;
    }

    .tutor-note-completed {
        background-color: #2ecc71;
        color: #1e1e1e;
        opacity: 0.7;
    }

    .tutor-note-error {
        background-color: #e74c3c;
        animation: shake 0.5s;
    }

    .tutor-note-locked {
        opacity: 0.5;
    }

    @keyframes shake {
        0% { transform: translateX(0); }
        25% { transform: translateX(-5px); }
        50% { transform: translateX(5px); }
        75% { transform: translateX(-5px); }
        100% { transform: translateX(0); }
    }
    </style>
    """, unsafe_allow_html=True)


LEFT_HAND_NOTES = ['C4', 'D4', 'E4', 'F4', 'G4']
RIGHT_HAND_NOTES = ['A4', 'B4', 'C5', 'D5', 'E5']
NOTES = LEFT_HAND_NOTES + RIGHT_HAND_NOTES

SONGS = {
    "Himno a la Alegría": ['E4', 'E4', 'F4', 'G4', 'G4', 'F4', 'E4', 'D4', 'C4', 'C4', 'D4', 'E4'],
    "Estrellita": ['C4', 'C4', 'G4', 'G4', 'A4', 'A4', 'G4', 'F4', 'F4', 'E4', 'E4'],
    "Jingle Bells": ['E4', 'E4', 'E4', 'E4', 'E4', 'E4', 'E4', 'G4', 'C4', 'D4', 'E4'],
    "Escala Básica": ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5', 'D5', 'E5'],
    "Melodía Zen": ['C4', 'E4', 'G4', 'A4', 'C5', 'E5', 'D5', 'B4', 'G4']
}

if "run" not in st.session_state:
    st.session_state.run = False
if "tutor_mode" not in st.session_state:
    st.session_state.tutor_mode = False
if "current_note_idx" not in st.session_state:
    st.session_state.current_note_idx = 0
if "feedback_status" not in st.session_state:
    st.session_state.feedback_status = "waiting" # waiting, success, retry
if "last_success_time" not in st.session_state:
    st.session_state.last_success_time = 0


with st.sidebar:
    st.title(" Piano Control")
    
    # Controles principales
    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("▶️ INICIAR", use_container_width=True):
            st.session_state.run = True
    with col_btn2:
        if st.button("⏹️ PARAR", use_container_width=True):
            st.session_state.run = False
            st.rerun()

    st.divider()
    
    # Configuración técnica
    st.subheader("Configuración")
    press_threshold = st.slider("Sensibilidad de toque", 5, 25, 8)
    
    st.divider()

    # Modo Tutor
    st.subheader("🎓 Modo Tutor")
    tutor_on = st.checkbox("Activar Guía Interactiva", value=st.session_state.tutor_mode)
    if tutor_on != st.session_state.tutor_mode:
        st.session_state.tutor_mode = tutor_on
        st.session_state.current_note_idx = 0
        st.session_state.feedback_status = "waiting"
        st.rerun()
    
    st.divider()
    
    # Sección de Sinfonías
    st.subheader("🎼 Partituras Rápidas")
    cancion = st.selectbox("Elige una canción para practicar:", list(SONGS.keys()))

    # Mostrar partitura solo si NO estamos en modo tutor (para evitar redundancia)
    if not st.session_state.tutor_mode:
        if cancion == "Himno a la Alegría":
            st.markdown("<div class='sheet-music'>E4 E4 F4 G4 | G4 F4 E4 D4 | C4 C4 D4 E4</div>", unsafe_allow_html=True)
        elif cancion == "Estrellita":
            st.markdown("<div class='sheet-music'>C4 C4 G4 G4 | A4 A4 G4 | F4 F4 E4 E4</div>", unsafe_allow_html=True)
        elif cancion == "Jingle Bells":
            st.markdown("<div class='sheet-music'>E4 E4 E4 | E4 E4 E4 | E4 G4 C4 D4 E4</div>", unsafe_allow_html=True)
        elif cancion == "Escala Básica":
            st.markdown("<div class='sheet-music'>C4 D4 E4 F4 G4 (Izq) | A4 B4 C5 D5 E5 (Der)</div>", unsafe_allow_html=True)
        elif cancion == "Melodía Zen":
            st.markdown("<div class='sheet-music'>C4 E4 G4 | A4 C5 E5 | D5 B4 G4</div>", unsafe_allow_html=True)


# 4. ÁREA PRINCIPAL (VIDEO Y FEEDBACK)
st.title("Sistema de Piano Virtual por Visión")

tutor_placeholder = st.empty()

# Layout simplificado: Solo Frame de Video (sin columnas laterales)
frame_placeholder = st.empty()


# 5. INICIALIZACIÓN DE PROCESAMIENTO
tracker = HandTrackerOptimized(max_hands=2)
player = SoundPlayer(NOTES)

try:
    with open("desk_edge_calibration.json", "r") as f:
        borde_y = json.load(f)["edge_y"]
except:
    borde_y = 380

# 6. BUCLE DE VIDEO (OPENCV)
if st.session_state.run:
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    pressed = {i: False for i in range(10)}

    while st.session_state.run:
        ret, frame = cap.read()
        if not ret: break

        frame = cv2.flip(frame, 1)
        manos = tracker.get_all_fingertips(frame)

        if manos:
            manos.sort(key=lambda h: 0 if h["hand"] == "left" else 1)

        dedos = []
        for mano in manos:
            dedos.extend(mano["fingertips_3d"])

        while len(dedos) < 10:
            dedos.append(None)
        dedos = dedos[:10]

        active_notes = []

        for i, pos in enumerate(dedos):
            if pos is None:
                pressed[i] = False
                continue

            x, y, z = pos
            dist = abs(y - borde_y)

            # Lógica de detección de toque
            if dist <= press_threshold and not pressed[i]:
                pressed[i] = True
                player.play_note_by_index(i)
            elif dist > press_threshold + 5:
                pressed[i] = False

            if pressed[i]:
                active_notes.append(NOTES[i])



            # DISEÑO DE PUNTOS Y LETRAS
            # Punto pequeño (Radio 6)
            color_punto = (0, 255, 127) if pressed[i] else (255, 200, 0)
            cv2.circle(frame, (int(x), int(y)), 6, color_punto, -1)

            # Texto: Blanco con borde negro (Contraste alto)
            texto = NOTES[i]
            pos_texto = (int(x) - 12, int(y) - 20)
            # Sombra/Borde
            cv2.putText(frame, texto, pos_texto, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3)
            # Frente
            cv2.putText(frame, texto, pos_texto, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        # === LÓGICA DEL TUTOR ===
        if st.session_state.tutor_mode:
            target_notes = SONGS[cancion]
            
            # Verificar si ya terminamos la canción
            if st.session_state.current_note_idx >= len(target_notes):
                tutor_placeholder.markdown("""
                <div class='tutor-bar' style="background-color: #f1c40f; color: black; border: 2px solid #fff;">
                    <span class='tutor-note'>🏆</span>
                    <span class='tutor-msg'>¡Canción Completada! Selecciona otra.</span>
                </div>
                """, unsafe_allow_html=True)
            else:
                target_note = target_notes[st.session_state.current_note_idx]
                
                # Manejo de tiempos y estados
                if st.session_state.feedback_status == "success":
                    if time.time() - st.session_state.last_success_time > 1.0:
                        st.session_state.feedback_status = "waiting"
                        st.session_state.current_note_idx += 1
                
                elif st.session_state.feedback_status != "success":
                   if target_note in active_notes:
                       st.session_state.feedback_status = "success"
                       st.session_state.last_success_time = time.time()
                   elif len(active_notes) > 0:
                       st.session_state.feedback_status = "retry"
                
                # Renderizar UI del Tutor (Tren de Notas)
                # Construir HTML con VENTANA DESLIZANTE (Sliding Window)
                # Mostrar solo un rango de notas alrededor de la actual para evitar sobrecarga y scroll vertical
                window_size_before = 2
                window_size_after = 6
                
                start_idx = max(0, st.session_state.current_note_idx - window_size_before)
                end_idx = min(len(target_notes), st.session_state.current_note_idx + window_size_after)
                
                render_notes = target_notes[start_idx:end_idx]
                
                notes_items = []
                
                # Indicador de inicio si hay notas antes
                if start_idx > 0:
                     notes_items.append("<div class='tutor-note-item tutor-note-locked'><span style='font-size: 1.2rem;'>...</span></div>")

                for i, note in enumerate(render_notes):
                    real_idx = start_idx + i
                    state_class = ""
                    icon = ""
                    
                    if real_idx < st.session_state.current_note_idx:
                        state_class = "tutor-note-completed"
                        icon = "✔"
                    elif real_idx == st.session_state.current_note_idx:
                        if st.session_state.feedback_status == "retry":
                            state_class = "tutor-note-active tutor-note-error"
                        elif st.session_state.feedback_status == "success":
                             state_class = "tutor-note-completed"
                        else:
                            state_class = "tutor-note-active"
                        icon = "👇"
                    else:
                        state_class = "tutor-note-locked"
                        icon = "•"

                    notes_items.append(f"<div class='tutor-note-item {state_class}'><span style='font-size: 0.8rem;'>{icon}</span><span style='font-size: 1.2rem;'>{note}</span></div>")

                # Indicador de fin si hay más notas
                if end_idx < len(target_notes):
                     notes_items.append("<div class='tutor-note-item tutor-note-locked'><span style='font-size: 1.2rem;'>...</span></div>")

                # Unir items y cerrar contenedor
                notes_html = f"<div class='tutor-bar'>{''.join(notes_items)}</div>"
                
                if st.session_state.feedback_status == "retry":
                    sub_msg = f"<div style='text-align: center; color: #e74c3c; font-weight: bold; margin-bottom: 5px; height: 20px;'>❌ ¡Ups! Intenta con {target_note}</div>"
                elif st.session_state.feedback_status == "success":
                    sub_msg = f"<div style='text-align: center; color: #2ecc71; font-weight: bold; margin-bottom: 5px; height: 20px;'>✨ ¡Correcto!</div>" 
                else:
                     sub_msg = f"<div style='text-align: center; color: #aaa; margin-bottom: 5px; height: 20px;'>Toca la nota resaltada</div>"

                # Usar unsafe_allow_html=True explícitamente y asegurarse de que sea una cadena limpia
                final_html = f"{notes_html}{sub_msg}"
                tutor_placeholder.markdown(final_html, unsafe_allow_html=True)
        else:
             tutor_placeholder.empty()
        # === FIN LÓGICA TUTOR ===

        # Línea de guía
        cv2.line(frame, (0, borde_y), (frame.shape[1], borde_y), (180, 180, 180), 6)

        # Actualizar visualización en Streamlit
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_placeholder.image(frame_rgb, channels="RGB", use_container_width=True)

        # Mostrar nota activa en el indicador derecho (SOLO si NO estamos en modo tutor)
        # if active_notes and not st.session_state.tutor_mode:
        #      note_placeholder.markdown(f"<div class='note-box'>{' '.join(sorted(active_notes))}</div>", unsafe_allow_html=True)
        # else:
        #      note_placeholder.markdown("<div class='note-box'>--</div>", unsafe_allow_html=True)

    cap.release()