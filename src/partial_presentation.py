import streamlit as st
import json
import pandas as pd
from datetime import datetime
import os

# Configuraciones iniciales
st.set_page_config(
    page_title="Presentación: Piano Virtual con IA",
    page_icon="🎹",
    layout="wide"
)

USERS_FILE = "data/users.json"

@st.cache_data
def load_data():
    if not os.path.exists(USERS_FILE):
        return None
    with open(USERS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

# === ESTILOS CSS ===
st.markdown("""
<style>
    .main { background-color: #0e1117; }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #1a1c24;
        border-radius: 4px 4px 0 0;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
    }
    .metric-card {
        background-color: #1e1e2e;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #3498db;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🎹 Proyecto: Piano Virtual con IA")
st.markdown("### Presentación Técnica y Analítica de Usuarios")
st.divider()

# Cargar Datos
data = load_data()

# Crear Pestañas
tab_arquitectura, tab_ui, tab_analitica = st.tabs([
    "🏗️ Arquitectura y Resumen", 
    "🖼️ Visualización UI", 
    "📊 Analítica de Estudiantes"
])

# --- TAB 1: ARQUITECTURA ---
with tab_arquitectura:
    st.header("1. Resumen del Proyecto")
    st.markdown("""
    El **Piano Virtual con IA** es una aplicación interactiva diseñada para enseñar los fundamentos del piano utilizando únicamente una cámara web. 
    Elimina la barrera de entrada al no requerir un instrumento físico, fomentando el aprendizaje musical mediante visión por computadora y gamificación.
    """)
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Módulos Principales (Core Engine)")
        st.markdown("""
        * 👁️ **Visión por Computadora (`deteccion_manos.py`):** Utiliza Google MediaPipe para rastrear las yemas de los dedos en espacio 3D con algoritmos de suavizado.
        * 🎵 **Motor de Audio (`reproductor_notas.py`):** Sistema asíncrono con `pygame` para reproducir las notas musicales sin bloquear la interfaz visual.
        * 📈 **Motor de Evaluación (`metrics.py`):** Lógica que determina si un estudiante acierta o falla una nota en el *Modo Tutor*.
        """)
        
    with col2:
        st.subheader("Capas de Datos y Extensibilidad")
        st.markdown("""
        * 💾 **Persistencia (`data_manager.py`):** Base de datos JSON local para perfiles de estudiantes, historiales de sesiones y cálculo offline de Niveles (Principiante, Intermedio, Experto).
        * 🎼 **Soporte MIDI (`midi_loader.py`):** Permite a los usuarios subir sus propios archivos `.mid`, el sistema extrae automáticamente la pista de piano y la adapta a la aplicación.
        """)

# --- TAB 2: UI (SNAPSHOTS) ---
with tab_ui:
    st.header("2. Interacción y Experiencia de Usuario")
    st.markdown("Debido a restricciones de demostración, aquí se describe el flujo de UX principal sin activar la cámara en vivo.")
    
    st.info("💡 **Air Piano:** El usuario 'toca' el aire. Cuando sus dedos cruzan un umbral 'Y' calibrado, el sistema renderiza un punto verde y emite el sonido de la nota correspondiente.")
    
    st.markdown("### El Modo Tutor Inteligente")
    st.markdown("""
    Funciona como un juego rítmico.
    - **Tren de Notas:** Una barra horizontal muestra la nota actual que debe tocarse (resaltada) y las siguientes a venir.
    - **Feedback Inmediato:** 
        - ✅ Si acierta, la nota avanza en verde.
        - ❌ Si falla, la nota actual se vuelve roja y 'tiembla', deteniendo el avance hasta que el estudiante corrija su error.
    - **Resumen Final:** Al terminar la partitura, se calcula un Score del 0 al 100 y se guarda la sesión en su perfil.
    """)

# --- TAB 3: ANALÍTICA ---
with tab_analitica:
    st.header("3. Analítica General de Estudiantes")
    
    if not data or 'users' not in data or not data['users']:
        st.warning("No hay datos de usuarios registrados en la base de datos (users.json).")
    else:
        users = data['users']
        
        # Preparar dataframes para visualización corporativa
        kpi_data = []
        for uid, udata in users.items():
            name = udata['profile']['name']
            stats = udata['stats']
            kpi_data.append({
                "Estudiante": name,
                "Nivel": stats['level'],
                "Precisión": stats['global_accuracy'],
                "Sesiones": stats['total_sessions']
            })
            
        df_kpi = pd.DataFrame(kpi_data)
        
        # Métricas Globales del Sistema
        st.subheader("Métricas Globales del Sistema")
        colA, colB, colC = st.columns(3)
        colA.metric("Total de Estudiantes", len(users))
        colB.metric("Promedio de Precisión", f"{df_kpi['Precisión'].mean():.1f}%")
        colC.metric("Sesiones Totales Impartidas", df_kpi['Sesiones'].sum())
        
        st.divider()
        
        # Gráficos de comparativa
        st.subheader("Comparativa por Estudiantes")
        
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            st.markdown("**Precisión Global por Estudiante**")
            st.bar_chart(df_kpi.set_index("Estudiante")["Precisión"])
            
        with col_g2:
            st.markdown("**Cantidad de Sesiones de Práctica**")
            st.bar_chart(df_kpi.set_index("Estudiante")["Sesiones"])
            
        st.divider()
        
        # Selección detallada por estudiante
        st.subheader("Detalle Individual (Simulación del Portal de Profesor)")
        selected_user = st.selectbox("Seleccione un estudiante para ver su evolución:", df_kpi['Estudiante'].tolist())
        
        # Encontrar el usuario seleccionado
        user_history = []
        for uid, udata in users.items():
            if udata['profile']['name'] == selected_user:
                user_history = udata.get('history', [])
                break
                
        if user_history:
            # Evolución del usuario a lo largo de sus sesiones
            history_data = []
            for i, session in enumerate(user_history):
                metrics = session.get('metrics', {})
                history_data.append({
                    "Nº Sesión": i + 1,
                    "Canción": session['song_title'],
                    "Precisión": metrics.get('accuracy_percent', 0),
                    "Score": metrics.get('score', 0)
                })
                
            df_hist = pd.DataFrame(history_data)
            
            st.markdown(f"**Evolución de Precisión de {selected_user}**")
            # Gráfico de línea simple
            st.line_chart(df_hist.set_index("Nº Sesión")[["Precisión", "Score"]])
            
            # Mostrar tabla detallada
            st.markdown(f"**Historial de Prácticas - {selected_user}**")
            st.dataframe(df_hist, use_container_width=True, hide_index=True)
            
        else:
            st.info(f"{selected_user} aún no tiene sesiones registradas.")

st.sidebar.markdown("""
**ℹ️ Sobre esta presentación**
Este panel es un módulo **solo de lectura** (`src/partial_presentation.py`).
No inicializa la cámara web, OpenCV ni MediaPipe, sirviendo exclusivamente como herramienta de exposición analítica y arquitectónica del proyecto.
""")
