# Plan de Implementación: Guía Tutor para Piano Virtual

## 1. Descripción General
La funcionalidad "Guía Tutor" es un asistente interactivo que enseñará al usuario a tocar las canciones disponibles en el sistema, nota por nota.

El sistema mostrará qué nota se debe tocar a continuación y esperará a que el usuario la toque correctamente. Si el usuario acierta, el sistema celebrará el éxito y avanzará a la siguiente nota. Si se equivoca, le pedirá que intente de nuevo.

## 2. Objetivo Pedagógico (Explicación Simple)
¡Imagina que tienes un profesor de piano mágico dentro de la pantalla! 🧙‍♂️🎹
El profesor te dirá: *"¡Ahora toca la nota DO!"*.
Tú buscas la nota con tu dedo y la tocas.
- Si lo haces bien, el profesor se pone feliz y te dice: *"¡Muy bien! Ahora toca RE"*. 🌟
- Si te equivocas, no pasa nada, el profesor te dirá: *"Ups, intenta otra vez"*. 😅
¡Así aprenderás canciones completas jugando paso a paso!

## 3. Ubicación en la Interfaz
La guía se ubicará en la **parte superior** de la pantalla, justo encima del video de la cámara.
Usaremos un contenedor ancho (`st.container` o `st.columns`) que sea lo primero que veas, para que las instrucciones sean claras y fáciles de leer sin quitar la vista de tus manos.

## 4. Estados Visuales de la Guía

La guía tendrá 3 caras (estados) diferentes:

1.  **🔵 Esperando (Modo Normal):**
    - **Color:** Azul o Neutro.
    - **Mensaje:** "Toca la nota: **[NOTA]**" (ej. C4).
    - **Icono:** 🎵 o 👆.
    - **Acción:** El sistema está atento a tus dedos.

2.  **🟢 ¡Correcto! (Éxito):**
    - **Color:** Verde brillante.
    - **Mensaje:** "¡Excelente! 🎉".
    - **Icono:** ✅.
    - **Acción:** Suena un sonido de éxito visual y pasamos a la siguiente nota tras un breve momento.

3.  **🔴 Incorrecto (Error):**
    - **Color:** Rojo suave o Naranja (para no frustrar).
    - **Mensaje:** "Esa no es, busca **[NOTA]**".
    - **Icono:** ❌ o ⚠️.
    - **Acción:** Te anima a probar de nuevo.

## 5. Flujo Paso a Paso del Tutorial

1.  **Inicio:** El usuario selecciona una canción (por ejemplo, "Estrellita") y activa el modo "Aprender/Tutor".
2.  **Preparación:** El sistema carga las notas de la canción en una lista (ej: `['C4', 'C4', 'G4', 'G4', ...]`).
3.  **Paso 1:** El sistema dice: "Toca C4".
4.  **Detección:** El usuario mueve su dedo.
    - El sistema detecta qué nota tocó el usuario usando la cámara.
5.  **Verificación:**
    - ¿La nota tocada es **C4**?
        - **SÍ:** Cambia estado a **Verde** ("¡Bien!"). Espera 1 segundo. Avanza al siguiente paso.
        - **NO:** Cambia estado a **Rojo** ("Intenta de nuevo"). Mantiene el objetivo en C4.
6.  **Progreso:** El sistema repite esto nota por nota.
7.  **Final:** Al terminar todas las notas, sale un mensaje de "¡Felicidades! Completaste la canción 🏆".

## 6. Partes del Proyecto Actual que se Usarán (Sin Modificar)
Vamos a aprovechar todo lo que ya funciona:
- **`HandTrackerOptimized`:** Seguirá detectando dónde están los dedos. No lo tocaremos.
- **`SoundPlayer`:** Seguirá reproduciendo los sonidos. No lo tocaremos.
- **`NOTES` y Listas de Notas:** Usaremos las listas de notas ya definidas (`LEFT_HAND_NOTES`, `RIGHT_HAND_NOTES`) para saber qué notas existen.
- **Lógica de Detección (`dist <= press_threshold`):** Usaremos el mismo mecanismo actual para saber cuándo se ha "pulsado" una tecla.
- **Bucle Principal:** Todo ocurrirá dentro del `while st.session_state.run` existente.

## 7. Nuevas Variables y Estados Necesarios
Para que el profesor mágico tenga memoria, necesitamos guardar algunas cosas (en `st.session_state`):

- `tutor_mode`: (Booleano) Para saber si estamos en modo práctica libre o en modo tutor.
- `target_song`: (Lista) La lista de notas de la canción elegida (ej. `['C4', 'C4', 'G4']`).
- `current_note_idx`: (Número) Un contador para saber por qué nota vamos (0, 1, 2...).
- `feedback_status`: (Texto) Para controlar el color y mensaje ('waiting', 'success', 'retry').
- `last_success_time`: (Tiempo) Para poder hacer una pausa de celebración antes de pedir la siguiente nota.

## 8. Consideraciones para No Romper Nada
- **No bloquear el video:** La verificación de la nota debe ser instantánea (milisegundos) para que el video no se congele.
- **Respetar la configuración:** Si el usuario cambió la sensibilidad, el tutor debe respetar esa sensibilidad.
- **Independencia:** El código del tutor debe estar "aislado" lógicamente. Si desactivamos el modo tutor, el piano debe funcionar exactamente igual que antes.
- **Coexistencia:** Podremos ver las partituras normales y el tutor al mismo tiempo, o elegir ocultar las partituras si el tutor ya nos dice qué tocar.

---
**Nota al Ingeniero:** Este plan añade una capa de lógica *sobre* la existente, sin alterar el núcleo de detección y reproducción. Es seguro y modular.

## 9. Ajuste de Diseño UI (Solicitado)

**Objetivo:** Eliminar el desplazamiento vertical (scroll) y asegurar que la guía nunca obstruya la visión de la cámara ni del usuario, manteniendo una estética profesional y limpia.

### Cambios Visuales Proporcionados
1.  **Compactación del Contenedor:**
    - Transformar el área grande de "Banner" en una **Barra de Estado** delgada y horizontal (tipo "Badge" o "Status Bar").
    - Altura máxima reducida para ocupar el mínimo espacio vertical posible.

2.  **Ubicación y Comportamiento:**
    - **Posición:** Parte superior inmediata, pero integrada como una tira informativa.
    - **Estilo:** Diseño tipo "cápsula" o barra completa con esquinas redondeadas, usando colores sólidos pero menos invasivos.

3.  **Contenido Simplificado:**
    - Texto principal: Solo la nota objetivo (ej. "C4") en grande.
    - Texto secundario: Mensaje corto en una línea (ej. "Toca la nota", "¡Bien!").
    - Eliminar saltos de línea innecesarios y márgenes grandes (paddings reducidos).

4.  **Paleta de Colores Ajustada (Menos Invasiva):**
    - **Esperando:** Fondo Azul/Gris oscuro con texto claro (para no deslumbrar).
    - **Éxito:** Verde esmeralda (más sutil que verde neón).
    - **Error:** Naranja quemado o Rojo suave (menos agresivo).

### Implementación Técnica (Layout)
- Usar `st.columns` para alinear el indicador de tutor horizontalmente con otros elementos si es necesario, o un `st.container` con estilos CSS personalizados para altura fija.
- **CSS Tuning:** Inyectar CSS específico para reducir el `padding` y `margin` del contenedor del tutor para que "flote" o se asiente sin empujar el video hacia abajo.

**Resultado Esperado:** El usuario ve la instrucción clara arriba, pero el video de su rostro y manos permanece en el centro visual sin necesidad de hacer scroll.

## 10. Mejora Avanzada: Guía de Progresión Visual por Notas (Tipo “Tren”)

**Objetivo:** Mejorar la intuición del modo tutor mostrando toda la secuencia de notas de la canción, permitiendo que el usuario visualice el progreso completo, pero desbloqueando las notas una por una.

### Concepto Visual
La canción se representa como una fila horizontal de notas musicales, similar a un tren o camino de niveles.
Ejemplo: `[E4] — [C4] — [D4] — [E4]`

### Estados de Cada Nota
1.  **🔒 Bloqueada (Gris):** Nota futura, aún no disponible.
2.  **🔵 Activa (Azul):** Nota actual que el usuario debe tocar. La única interactiva.
3.  **✅ Completada (Verde):** Nota ya tocada correctamente. Parte del historial de éxito.
4.  **🔴 Error (Rojo suave, temporal):** Feedback visual breve si se toca una nota incorrecta en el turno activo.

### Flujo de Interacción
1.  Al iniciar, solo la primera nota está **🔵 Activa**. El resto están **🔒 Bloqueadas**.
2.  Usuario toca nota correcta -> La nota activa se vuelve **✅ Completada** y la siguiente pasa a **🔵 Activa**.
3.  Usuario toca nota incorrecta -> La nota activa parpadea en **🔴 Rojo** y vuelve a **🔵 Azul**.

### Implementación Técnica
- Renderizar una lista de elementos HTML `<span>` o `<div>` en línea.
- Usar un bucle para generar el HTML de todas las notas de la canción (`target_song`).
- Aplicar clases CSS dinámicas según el índice de la nota en relación con `current_note_idx`:
    - `index < current_note_idx`: Clase `.note-completed` (Verde).
    - `index == current_note_idx`: Clase `.note-active` (Azul/Rojo si error).
    - `index > current_note_idx`: Clase `.note-locked` (Gris).
- Mantener el contenedor con `overflow-x: auto` o similar si la canción es muy larga, para permitir scroll horizontal automático (o limitar a mostrar un "ventana" de notas próximas).

---

## 11. Extensión: Canciones Completas mediante MIDI

**Objetivo:** Permitir que el sistema soporte canciones completas reales (por ejemplo, versiones piano de canciones modernas) con secuencias largas de 100–300+ notas, manteniendo la modularidad, legalidad y escalabilidad del sistema.

### 11.1. Contexto y Principios

El sistema actual está diseñado para canciones cortas predefinidas (por ejemplo, "Estrellita" con ~20 notas). Para evolucionar hacia un tutor completo, necesitamos soportar canciones largas sin modificar el flujo existente ni comprometer la experiencia del usuario.

**Principios fundamentales:**
- **Legalidad:** No incluiremos canciones modernas directamente en el código. Solo proporcionaremos la **infraestructura** para que el usuario cargue sus propios archivos MIDI legalmente adquiridos.
- **Modularidad:** La extensión MIDI es una **capa adicional** que convierte archivos externos en el formato `target_song` existente. No modificamos la lógica del tutor.
- **Escalabilidad:** El sistema debe manejar canciones de cualquier longitud sin degradar la performance ni la UI.
- **Pedagogía nota por nota:** El tutor sigue operando nota por nota, no por compases ni acordes simultáneos (simplificación inicial).

### 11.2. Arquitectura de Integración MIDI

#### 11.2.1. Flujo General
1. **Usuario selecciona "Cargar canción MIDI"** en la interfaz.
2. **Sistema lee el archivo MIDI** y extrae la secuencia de notas para una mano (mano derecha por defecto, configurable).
3. **Conversión a formato interno:** La lista de notas MIDI se transforma en una lista de strings `['C4', 'D4', 'E4', ...]` compatible con `target_song`.
4. **Activación del tutor:** El usuario inicia el modo tutor con esta nueva canción cargada.
5. **Flujo normal:** A partir de aquí, el sistema funciona exactamente igual que con canciones predefinidas (secciones 5, 7, 9 y 10 del plan).

#### 11.2.2. Biblioteca para Parsing MIDI
**Herramienta recomendada:** `mido` (Python)
- **Ventajas:** Ligera, compatible con Python, fácil instalación (`pip install mido`).
- **Función principal:** Leer archivos `.mid` y extraer eventos de notas (Note On/Off).

**Pseudocódigo de conversión:**
```python
import mido

def load_song_from_midi(file_path, track_index=0):
    """
    Carga un archivo MIDI y extrae la secuencia de notas como lista de strings.
    
    Args:
        file_path: Ruta al archivo .mid
        track_index: Índice del track MIDI a procesar (por defecto el primero)
    
    Returns:
        Lista de notas en formato ['C4', 'D4', 'E4', ...]
    """
    mid = mido.MidiFile(file_path)
    notes = []
    
    for msg in mid.tracks[track_index]:
        if msg.type == 'note_on' and msg.velocity > 0:
            note_name = midi_number_to_note(msg.note)  # Función auxiliar
            notes.append(note_name)
    
    return notes

def midi_number_to_note(midi_num):
    """Convierte número MIDI (0-127) a formato 'C4', 'D#5', etc."""
    # Implementar mapeo estándar MIDI → Nota + Octava
    # Ejemplo: 60 = C4, 61 = C#4, 62 = D4...
    pass
```

#### 11.2.3. Integración con `target_song`
**Sin cambios en la lógica existente:**
- La lista de notas obtenida del MIDI se asigna directamente a `st.session_state.target_song`.
- El índice `current_note_idx` comienza en 0.
- El tutor funciona exactamente igual, independientemente de si la canción tiene 20 o 300 notas.

### 11.3. Soporte de Canciones Largas (100–300+ Notas)

#### 11.3.1. Desafíos Técnicos
- **Performance:** Listas largas no representan un problema en Python (operaciones O(1) para acceso por índice).
- **UI/UX:** El "tren de notas" (sección 10) necesita estrategias para evitar saturar la pantalla.

#### 11.3.2. Estrategia de Visualización: Ventana Deslizante

**Problema:** Mostrar 300 notas en una fila horizontal genera scroll masivo y dificulta la concentración.

**Solución:** Implementar una **ventana deslizante** que muestre solo un subconjunto de notas alrededor de la nota actual.

**Parámetros de la ventana:**
- **Notas completadas visibles (atrás):** 3–5 notas.
- **Nota activa:** Siempre visible y centrada.
- **Notas próximas (adelante):** 5–10 notas.

**Ejemplo visual:**
```
[Nota -3: ✅] [Nota -2: ✅] [Nota -1: ✅] [NOTA ACTUAL: 🔵] [Nota +1: 🔒] [Nota +2: 🔒] ... [Nota +10: 🔒]
```

**Implementación técnica:**
```python
# Pseudocódigo para generar la ventana visible
window_behind = 3  # Notas completadas visibles
window_ahead = 10  # Notas próximas visibles

visible_start = max(0, current_note_idx - window_behind)
visible_end = min(len(target_song), current_note_idx + window_ahead + 1)

visible_notes = target_song[visible_start:visible_end]
```

**Indicador de progreso global:**
- Añadir una barra de progreso pequeña debajo del tren: `"Progreso: 45/300 notas (15%)"`.
- Esto da contexto al usuario sin saturar la vista.

#### 11.3.3. Optimización de Renderizado
- **Renderizado condicional:** Solo regenerar el HTML del tren cuando `current_note_idx` cambia (evitar redibujado en cada frame de video).
- **CSS optimizado:** Usar `display: inline-block` o `flexbox` para las notas, con `overflow-x: hidden` en el contenedor (la ventana deslizante hace innecesario el scroll).

### 11.4. Consideraciones de Selección de Mano

**Problema:** Los archivos MIDI de canciones reales suelen tener múltiples tracks (mano izquierda, mano derecha, bajo, percusión, etc.).

**Soluciones:**
1. **Selección automática:** Por defecto, usar el track con más eventos de notas en el rango del piano (MIDI 21–108).
2. **Selección manual:** Permitir al usuario elegir el track en la UI antes de cargar (mediante un dropdown).
3. **Simplificación inicial:** Procesar solo mano derecha (track 0 o 1) en la versión MVP. Expandir a dos manos en versiones futuras.

**Filtrado de complejidad:**
- **Ignorar acordes simultáneos (polifónicos):** Si dos o más notas suenan al mismo tiempo, tomar solo la más aguda (simplificación pedagógica).
- **Normalización de duraciones:** Ignorar la duración de las notas MIDI. El tutor solo se enfoca en la secuencia, no en el ritmo (versión inicial).

### 11.5. Interfaz de Usuario para MIDI

**Ubicación:** Panel lateral o sección superior antes de activar el tutor.

**Componentes UI necesarios:**
1. **Selector de archivo:** `st.file_uploader("Cargar archivo MIDI (.mid)", type=['mid', 'midi'])`.
2. **Vista previa de la canción:**
   - Nombre del archivo.
   - Número total de notas detectadas.
   - Primeras 10 notas de la secuencia (para verificar).
3. **Opciones avanzadas (opcional):**
   - Selección de track (dropdown).
   - Filtro de rango de octavas (por si el usuario solo quiere practicar octavas medias).
4. **Botón activador:** "Usar esta canción en el tutor".

**Ejemplo de flujo UI:**
```
┌──────────────────────────────────────────┐
│ 🎼 Cargar Canción Personalizada          │
├──────────────────────────────────────────┤
│ [📁 Seleccionar archivo MIDI]            │
│                                          │
│ Canción cargada: "Canon_in_D.mid"       │
│ Total de notas: 187                      │
│ Primeras notas: D4, F#4, G4, A4...       │
│                                          │
│ [✓ Usar esta canción]                   │
└──────────────────────────────────────────┘
```

### 11.6. Mantenimiento del "Tren de Notas" Sin Scroll Vertical

**Requisito:** El tren debe permanecer en la parte superior de la interfaz, sin empujar el video de la cámara hacia abajo.

**Estrategias:**
1. **Altura fija:** El contenedor del tren tiene altura máxima fija (ej. `60px`), independientemente del número de notas.
2. **Ventana deslizante (como se definió arriba):** Solo mostrar un subconjunto de notas, eliminando la necesidad de scroll horizontal masivo.
3. **Layout persistente:** Usar CSS absolute/fixed positioning si es necesario para anclar el tren en la zona superior, permitiendo que el video ocupe el resto del viewport.

**CSS ejemplo:**
```css
.note-train-container {
    position: sticky;
    top: 0;
    height: 60px;
    overflow: hidden;  /* No scroll vertical */
    white-space: nowrap;  /* Notas en línea horizontal */
    z-index: 100;  /* Siempre encima del video */
}
```

### 11.7. Legalidad y Responsabilidad

> [!IMPORTANT]
> **El sistema NO incluye canciones modernas protegidas por derechos de autor.**

**Clarificaciones:**
- El software proporciona solo la herramienta de carga y procesamiento.
- La responsabilidad del contenido MIDI recae en el usuario final.
- Comparable a un reproductor de música: el reproductor no infringe derechos, el uso indebido de archivos lo hace.

**Mensajes legales recomendados en la UI:**
```
⚖️ Asegúrate de tener los derechos o licencias necesarias 
para usar los archivos MIDI que cargues. Este sistema 
solo procesa archivos proporcionados por ti.
```

### 11.8. Escalabilidad y Extensiones Futuras

**Arquitectura preparada para:**
1. **Soporte de dos manos (ambidiestro):** Procesar dos tracks simultáneamente y mostrar dos trenes (uno por mano).
2. **Análisis de dificultad:** Calcular métricas como:
   - Número de saltos de octava.
   - Variedad de notas.
   - Velocidad promedio (si se añade el componente rítmico).
3. **Biblioteca comunitaria:** Permitir a usuarios compartir MIDI (con verificación de licencias Creative Commons).
4. **Generación automática de partituras:** Convertir la lista de notas en SVG de partitura tradicional (usando bibliotecas como `music21`).

### 11.9. Validación de la Integración

**Checklist de pruebas antes de implementar:**
- [ ] El archivo MIDI se carga sin errores.
- [ ] La conversión produce una lista de notas válida.
- [ ] La lista se asigna correctamente a `target_song`.
- [ ] El tutor funciona con canciones largas (300+ notas) sin lag.
- [ ] La ventana deslizante muestra siempre la nota actual centrada.
- [ ] El progreso se actualiza correctamente.
- [ ] No hay scroll vertical no deseado.
- [ ] El video de la cámara permanece estable y visible.

### 11.10. Resumen de Cambios Necesarios

**Módulos nuevos:**
- `midi_loader.py`: Funciones para parsear MIDI y convertir a `target_song`.

**Modificaciones mínimas en `app.py`:**
- Añadir `st.file_uploader` para MIDI en la UI.
- Llamar a `load_song_from_midi()` cuando el usuario cargue un archivo.
- Asignar el resultado a `st.session_state.target_song`.

**Sin cambios en:**
- Lógica del tutor (secciones 5, 7).
- Detección de manos (`HandTrackerOptimized`).
- Reproducción de sonido (`SoundPlayer`).
- Estados de feedback (sección 4).

### 11.11. Diagrama de Flujo Completo

```mermaid
graph TD
    A[Usuario selecciona modo Tutor] --> B{¿Canción predefinida o MIDI?}
    B -->|Predefinida| C[Cargar canción hardcodeada]
    B -->|MIDI| D[Usuario sube archivo .mid]
    D --> E[Sistema parsea MIDI con mido]
    E --> F[Extrae lista de notas del track seleccionado]
    F --> G[Convierte MIDI numbers a formato C4, D4, etc.]
    G --> H[Asigna lista a target_song]
    C --> H
    H --> I[Inicializa current_note_idx = 0]
    I --> J[Renderiza tren de notas con ventana deslizante]
    J --> K[Tutor entra en modo Esperando primera nota]
    K --> L{Usuario toca nota}
    L -->|Correcta| M[Estado: Éxito ✅ - Avanza nota]
    L -->|Incorrecta| N[Estado: Error ❌ - Mantiene nota actual]
    M --> O{¿Última nota?}
    N --> K
    O -->|No| K
    O -->|Sí| P[¡Felicidades! Canción completada 🏆]
```

---

**Conclusión de la Extensión:**

Esta sección añade capacidades profesionales al sistema sin comprometer su simplicidad pedagógica ni su arquitectura modular. El tutor seguirá funcionando nota por nota, pero ahora puede escalar a canciones reales completas, manteniendo la legalidad, la performance y la experiencia de usuario intactas.

El siguiente paso, una vez aprobado este plan, será implementar el módulo `midi_loader.py` y actualizar la UI de `app.py` con los controles de carga MIDI.