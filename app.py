import streamlit as st
import cv2
import json
import time

from src.deteccion_manos import HandTrackerOptimized
from src.reproductor_notas import SoundPlayer

# ========== FUNCIONES AUXILIARES PARA CONSTRUCCIÓN DE HTML ==========

def build_completion_html(song_length: int, is_custom: bool) -> str:
    """
    Genera HTML de finalización sin errores de interpolación.
    
    Args:
        song_length: Número total de notas de la canción
        is_custom: Si es una canción personalizada (MIDI)
    
    Returns:
        String HTML completo y seguro
    """
    custom_badge = ""
    if is_custom:
        custom_badge = '<div style="margin-top: 5px; font-size: 0.8rem;">🎹 Canción personalizada dominada</div>'
    
    html = (
        f"<div class='tutor-bar' style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border: 3px solid gold;'>"
        f"<div style='font-size: 2.5rem; margin-right: 15px;'>🏆</div>"
        f"<div style='display: flex; flex-direction: column; align-items: flex-start;'>"
        f"<span style='font-size: 1.4rem; font-weight: bold;'>¡Canción Completada!</span>"
        f"<span style='font-size: 0.9rem; opacity: 0.9;'>Tocaste {song_length} notas perfectamente</span>"
        f"{custom_badge}"
        f"</div>"
        f"</div>"
    )
    return html


def build_note_train_html(
    target_notes: list,
    current_idx: int,
    feedback_status: str,
    window_before: int = 2,
    window_after: int = 6
) -> str:
    """
    Construye el HTML de la barra de notas con ventana deslizante.
    
    Args:
        target_notes: Lista completa de notas de la canción
        current_idx: Índice de la nota actual
        feedback_status: Estado del feedback ('waiting', 'success', 'retry')
        window_before: Notas completadas visibles antes de la actual
        window_after: Notas futuras visibles después de la actual
    
    Returns:
        String HTML del tren de notas
    """
    start_idx = max(0, current_idx - window_before)
    end_idx = min(len(target_notes), current_idx + window_after)
    
    render_notes = target_notes[start_idx:end_idx]
    notes_items = []
    
    # Indicador de inicio si hay notas antes
    if start_idx > 0:
        notes_items.append("<div class='tutor-note-item tutor-note-locked'><span style='font-size: 1.2rem;'>...</span></div>")
    
    # Generar cada nota
    for i, note in enumerate(render_notes):
        real_idx = start_idx + i
        state_class = ""
        icon = ""
        
        if real_idx < current_idx:
            state_class = "tutor-note-completed"
            icon = "✔"
        elif real_idx == current_idx:
            if feedback_status == "retry":
                state_class = "tutor-note-active tutor-note-error"
            elif feedback_status == "success":
                state_class = "tutor-note-completed"
            else:
                state_class = "tutor-note-active"
            icon = "👇"
        else:
            state_class = "tutor-note-locked"
            icon = "•"
        
        notes_items.append(
            f"<div class='tutor-note-item {state_class}'>"
            f"<span style='font-size: 0.8rem;'>{icon}</span>"
            f"<span style='font-size: 1.2rem;'>{note}</span>"
            f"</div>"
        )
    
    # Indicador de fin si hay más notas
    if end_idx < len(target_notes):
        notes_items.append("<div class='tutor-note-item tutor-note-locked'><span style='font-size: 1.2rem;'>...</span></div>")
    
    # Unir items
    notes_html = f"<div class='tutor-bar'>{''.join(notes_items)}</div>"
    return notes_html


def build_progress_bar_html(current_idx: int, total_notes: int) -> str:
    """
    Construye la barra de progreso para canciones largas.
    
    Args:
        current_idx: Índice actual
        total_notes: Total de notas
    
    Returns:
        String HTML de la barra de progreso o string vacío si no aplica
    """
    if total_notes <= 20:
        return ""
    
    progress_pct = int((current_idx / total_notes) * 100)
    html = f"""<div style='width: 100%; max-width: 400px; margin: 10px auto; text-align: center;'>
    <div style='background: #2c2c3e; height: 8px; border-radius: 10px; overflow: hidden;'>
        <div style='background: linear-gradient(90deg, #3498db, #2ecc71); width: {progress_pct}%; height: 100%; transition: width 0.3s ease;'></div>
    </div>
    <span style='color: #aaa; font-size: 0.75rem; margin-top: 5px; display: block;'>
        Progreso: {current_idx}/{total_notes} notas ({progress_pct}%)
    </span>
</div>"""
    return html


def build_feedback_message_html(feedback_status: str, target_note: str) -> str:
    """
    Construye el mensaje de feedback según el estado.
    
    Args:
        feedback_status: Estado actual ('waiting', 'success', 'retry')
        target_note: Nota objetivo actual
    
    Returns:
        String HTML del mensaje de feedback
    """
    if feedback_status == "retry":
        return f"<div style='text-align: center; color: #e74c3c; font-weight: bold; margin-bottom: 5px; height: 20px;'>❌ ¡Ups! Intenta con {target_note}</div>"
    elif feedback_status == "success":
        return "<div style='text-align: center; color: #2ecc71; font-weight: bold; margin-bottom: 5px; height: 20px;'>✨ ¡Correcto!</div>"
    else:
        return "<div style='text-align: center; color: #aaa; margin-bottom: 5px; height: 20px;'>Toca la nota resaltada</div>"

def render_tutor_ui(tutor_placeholder, cancion, target_notes, current_idx, feedback_status, active_notes):
    """
    Gestiona el renderizado completo de la UI del tutor.
    Garantiza que el HTML sea válido y evita múltiples concatenaciones manuales.
    """
    # 1. Verificar si la canción terminó
    if current_idx >= len(target_notes):
        is_custom = cancion.startswith("🎼 ")
        html = build_completion_html(len(target_notes), is_custom)
        tutor_placeholder.markdown(html, unsafe_allow_html=True)
        return

    # 2. Construir componentes para el estado actual
    target_note = target_notes[current_idx]
    
    # Tren de notas (Sliding Window)
    notes_html = build_note_train_html(target_notes, current_idx, feedback_status)
    
    # Barra de progreso (para canciones largas)
    progress_html = build_progress_bar_html(current_idx, len(target_notes))
    
    # Mensaje de feedback
    feedback_html = build_feedback_message_html(feedback_status, target_note)
    
    # Renderizar todo junto
    final_html = f"{notes_html}{progress_html}{feedback_html}"
    tutor_placeholder.markdown(final_html, unsafe_allow_html=True)

# ========== FIN DE FUNCIONES AUXILIARES ==========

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
if "custom_song" not in st.session_state:
    st.session_state.custom_song = None
if "custom_song_name" not in st.session_state:
    st.session_state.custom_song_name = ""
if "last_rendered_idx" not in st.session_state:
    st.session_state.last_rendered_idx = -1
if "last_feedback_status" not in st.session_state:
    st.session_state.last_feedback_status = ""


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
    
    # Sección de carga MIDI
    st.subheader("🎹 Canciones Personalizadas")
    
    uploaded_midi = st.file_uploader(
        "Cargar archivo MIDI",
        type=['mid', 'midi'],
        help="⚖️ Asegúrate de tener los derechos necesarios para usar este archivo"
    )
    
    if uploaded_midi is not None:
        import tempfile
        import os
        from src.midi_loader import load_song_from_midi, get_midi_track_info
        
        # Guardar temporalmente el archivo
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mid') as tmp_file:
            tmp_file.write(uploaded_midi.read())
            tmp_path = tmp_file.name
        
        try:
            # Obtener información de tracks
            track_info = get_midi_track_info(tmp_path)
            
            # Mostrar selector si hay múltiples tracks con notas
            track_idx = 0
            if len(track_info) > 1:
                track_options = [
                    f"Track {info['track_index']}: {info['name']} ({info['note_count']} notas, {info['note_range_str']})"
                    for info in track_info
                ]
                selected = st.selectbox("Selecciona el track:", track_options, key="track_selector")
                track_idx = int(selected.split(":")[0].replace("Track ", ""))
            elif len(track_info) == 1:
                track_idx = track_info[0]['track_index']
                st.info(f"📝 Track detectado: {track_info[0]['name']} ({track_info[0]['note_count']} notas)")
            
            # Botón para cargar la canción
            if st.button("✅ Usar esta canción", type="primary", key="load_midi_btn"):
                # Cargar notas del MIDI con filtro del rango del piano
                midi_notes = load_song_from_midi(tmp_path, track_idx, filter_range=NOTES)
                
                if len(midi_notes) > 0:
                    st.session_state.custom_song = midi_notes
                    st.session_state.custom_song_name = uploaded_midi.name
                    st.success(f"✅ Cargadas {len(midi_notes)} notas de {uploaded_midi.name}")
                    
                    # Resetear tutor
                    st.session_state.current_note_idx = 0
                    st.session_state.feedback_status = "waiting"
                    st.rerun()
                else:
                    st.error("❌ No se encontraron notas válidas en el rango del piano (C4-E5)")
        
        finally:
            # Limpiar archivo temporal
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    # Mostrar información de canción cargada
    if st.session_state.custom_song is not None and len(st.session_state.custom_song) > 0:
        st.markdown("---")
        st.markdown(f"**📀 Canción cargada:** {st.session_state.custom_song_name}")
        st.caption(f"Total: {len(st.session_state.custom_song)} notas")
        preview = " → ".join(st.session_state.custom_song[:10])
        if len(st.session_state.custom_song) > 10:
            preview += " → ..."
        st.caption(f"Vista previa: {preview}")
        
        # Botón para limpiar canción personalizada
        if st.button("🗑️ Limpiar canción", key="clear_midi_btn"):
            st.session_state.custom_song = None
            st.session_state.custom_song_name = ""
            st.session_state.current_note_idx = 0
            st.rerun()
    
    st.divider()
    
    # Sección de Sinfonías
    st.subheader("🎼 Partituras Rápidas")
    
    # Combinar canciones predefinidas con personalizadas
    available_songs = list(SONGS.keys())
    if st.session_state.custom_song is not None and len(st.session_state.custom_song) > 0:
        available_songs.insert(0, "🎼 " + st.session_state.custom_song_name)
    
    cancion = st.selectbox("Elige una canción para practicar:", available_songs)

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
st.title("Sistema de Piano Virtual")

tutor_placeholder = st.empty()

# Layout de Video Centrado y Ajustado
_, col_cam, _ = st.columns([1, 8, 1])  # Aumentamos ancho de la columna central (video más grande)
with col_cam:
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

        # === LÓGICA DEL TUTOR (Refactorizada y Optimizada) ===
        if st.session_state.tutor_mode:
            target_notes = st.session_state.custom_song if cancion.startswith("🎼 ") else SONGS.get(cancion, [])
            
            if target_notes:
                # 1. Lógica de avance de estado (independiente del render)
                if st.session_state.current_note_idx < len(target_notes):
                    target_note = target_notes[st.session_state.current_note_idx]
                    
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

                # 2. Renderizado condicional: Solo si cambió el índice o el estado del feedback
                # Esto evita regenerar el DOM de Streamlit en cada frame (30fps -> 1fps aprox)
                current_state_key = f"{st.session_state.current_note_idx}_{st.session_state.feedback_status}"
                if current_state_key != getattr(st.session_state, "last_tutor_state", ""):
                    render_tutor_ui(
                        tutor_placeholder, 
                        cancion, 
                        target_notes, 
                        st.session_state.current_note_idx, 
                        st.session_state.feedback_status,
                        active_notes
                    )
                    st.session_state.last_tutor_state = current_state_key
        else:
            if getattr(st.session_state, "tutor_was_on", False):
                tutor_placeholder.empty()
                st.session_state.tutor_was_on = False
            st.session_state.last_tutor_state = ""
        
        if st.session_state.tutor_mode:
            st.session_state.tutor_was_on = True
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