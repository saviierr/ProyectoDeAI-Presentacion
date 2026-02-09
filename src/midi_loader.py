"""
MIDI Loader Module
Procesa archivos MIDI y los convierte al formato interno del Piano Virtual.
"""

import mido


def midi_number_to_note(midi_num):
    """
    Convierte un número MIDI (0-127) a formato de nota estándar (ej: 'C4', 'D#5').
    
    Args:
        midi_num (int): Número MIDI (0-127). Por ejemplo, 60 = C4.
    
    Returns:
        str: Nota en formato 'C4', 'D#5', etc.
    
    Examples:
        >>> midi_number_to_note(60)
        'C4'
        >>> midi_number_to_note(61)
        'C#4'
        >>> midi_number_to_note(62)
        'D4'
    """
    # Nombres de las notas en la escala cromática
    note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    
    # Calcular octava (MIDI: C4 = 60, C5 = 72, etc.)
    octave = (midi_num // 12) - 1
    
    # Calcular nota dentro de la octava
    note_index = midi_num % 12
    note_name = note_names[note_index]
    
    return f"{note_name}{octave}"


def load_song_from_midi(file_path, track_index=0, filter_range=None):
    """
    Carga un archivo MIDI y extrae la secuencia de notas como lista de strings.
    
    Args:
        file_path (str): Ruta al archivo MIDI (.mid)
        track_index (int): Índice del track MIDI a procesar (por defecto 0)
        filter_range (list): Lista de notas válidas para filtrar. Si se proporciona,
                           solo se incluirán notas en esta lista.
    
    Returns:
        list: Lista de notas en formato ['C4', 'D4', 'E4', ...]
    
    Examples:
        >>> load_song_from_midi('cancion.mid')
        ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5']
    """
    mid = mido.MidiFile(file_path)
    notes = []
    
    # Verificar que el track existe
    if track_index >= len(mid.tracks):
        track_index = 0
    
    # Variable para tracking de notas activas (para manejar polifonía)
    active_notes = []
    
    for msg in mid.tracks[track_index]:
        if msg.type == 'note_on' and msg.velocity > 0:
            # Convertir número MIDI a formato de nota
            note_name = midi_number_to_note(msg.note)
            
            # Filtrar si se especificó un rango
            if filter_range is None or note_name in filter_range:
                # Manejo de polifonía: si hay múltiples notas simultáneas,
                # tomamos la más aguda (simplificación pedagógica)
                if note_name not in active_notes:
                    notes.append(note_name)
                    active_notes.append(note_name)
        
        elif msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0):
            # Remover nota de las activas
            note_name = midi_number_to_note(msg.note)
            if note_name in active_notes:
                active_notes.remove(note_name)
    
    return notes


def get_midi_track_info(file_path):
    """
    Analiza un archivo MIDI y retorna información sobre todos los tracks disponibles.
    
    Args:
        file_path (str): Ruta al archivo MIDI
    
    Returns:
        list: Lista de diccionarios con información de cada track:
              - track_index (int): Índice del track
              - name (str): Nombre del track (si está disponible)
              - note_count (int): Número de eventos de nota en el track
              - note_range (tuple): Rango de notas (mínima, máxima) en formato MIDI
    
    Examples:
        >>> get_midi_track_info('cancion.mid')
        [
            {'track_index': 0, 'name': 'Piano', 'note_count': 127, 'note_range': (60, 84)},
            {'track_index': 1, 'name': 'Drums', 'note_count': 89, 'note_range': (36, 81)}
        ]
    """
    mid = mido.MidiFile(file_path)
    tracks_info = []
    
    for i, track in enumerate(mid.tracks):
        track_name = f"Track {i}"
        note_count = 0
        min_note = 127
        max_note = 0
        
        # Analizar mensajes del track
        for msg in track:
            # Buscar nombre del track
            if msg.type == 'track_name':
                track_name = msg.name
            
            # Contar notas
            elif msg.type == 'note_on' and msg.velocity > 0:
                note_count += 1
                min_note = min(min_note, msg.note)
                max_note = max(max_note, msg.note)
        
        # Solo incluir tracks que tengan notas
        if note_count > 0:
            tracks_info.append({
                'track_index': i,
                'name': track_name,
                'note_count': note_count,
                'note_range': (min_note, max_note),
                'note_range_str': f"{midi_number_to_note(min_note)} - {midi_number_to_note(max_note)}"
            })
    
    return tracks_info


def is_piano_range(note_range, piano_notes):
    """
    Verifica si un rango de notas MIDI está mayormente dentro del rango del piano virtual.
    
    Args:
        note_range (tuple): Tupla (min_note, max_note) en formato MIDI
        piano_notes (list): Lista de notas válidas del piano virtual
    
    Returns:
        bool: True si al menos 50% de las notas están en el rango del piano
    """
    min_note, max_note = note_range
    
    # Convertir todas las notas del rango a formato string
    total_notes = 0
    matching_notes = 0
    
    for midi_num in range(min_note, max_note + 1):
        note_str = midi_number_to_note(midi_num)
        total_notes += 1
        if note_str in piano_notes:
            matching_notes += 1
    
    # Retornar True si al menos 50% de las notas están en el piano
    return (matching_notes / total_notes) >= 0.5 if total_notes > 0 else False


def get_best_piano_track(file_path, piano_notes):
    """
    Encuentra el track más adecuado para piano en un archivo MIDI.
    
    Args:
        file_path (str): Ruta al archivo MIDI
        piano_notes (list): Lista de notas válidas del piano virtual
    
    Returns:
        int: Índice del mejor track para piano, o 0 si no se encuentra ninguno adecuado
    """
    tracks_info = get_midi_track_info(file_path)
    
    best_track = 0
    best_score = 0
    
    for track in tracks_info:
        score = 0
        
        # Priorizar tracks con "piano" en el nombre
        if 'piano' in track['name'].lower() or 'kbd' in track['name'].lower():
            score += 100
        
        # Priorizar tracks con más notas
        score += track['note_count']
        
        # Priorizar tracks en rango de piano
        if is_piano_range(track['note_range'], piano_notes):
            score += 50
        
        if score > best_score:
            best_score = score
            best_track = track['track_index']
    
    return best_track
