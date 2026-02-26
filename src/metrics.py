import time
from datetime import datetime
from typing import Dict, Any

class PerformanceTracker:
    def __init__(self, total_notes: int, song_name: str):
        """
        Inicializa el tracker para una nueva sesión.
        
        Args:
            total_notes: Número total de notas de la canción (el denominador del Score).
            song_name: Título de la canción.
        """
        self.song_name = song_name
        self.total_notes = total_notes
        self.start_time = time.time()
        
        # Contadores Métricas
        self.hits_first_try = 0  # Solo aciertos al primer intento
        self.total_misses = 0    # Errores acumulativos
        
        # Estado por nota (para asegurar regla First Try)
        # Diccionario index -> bool (True si ya falló al menos una vez)
        self.note_status: Dict[int, str] = {} # 'failed' o 'success_pending'
        self.current_note_idx = 0

    def start_note(self, note_idx: int):
        """Marca el inicio del seguimiento para una nota específica (si es necesario)."""
        self.current_note_idx = note_idx

    def record_hit(self, note_idx: int):
        """
        Registra un acierto.
        Regla: Solo cuenta como Hit si NO ha fallado previamente esa misma nota.
        """
        if note_idx not in self.note_status:
            # Es el primer intento y fue correcto
            self.hits_first_try += 1
            self.note_status[note_idx] = 'success'
        else:
            # Ya había fallado antes o ya estaba completada (edge case)
            pass

    def record_miss(self, note_idx: int):
        """
        Registra un error.
        Regla: Incrementa contador global de misses.
        Marca la nota actual como 'failed' para que futuros hits no sumen al score.
        """
        self.total_misses += 1
        
        # Si es el primer error en esta nota, la marcamos como "sucia"
        if note_idx not in self.note_status:
            self.note_status[note_idx] = 'failed'

    def finalize(self) -> Dict[str, Any]:
        """
        Cierra la sesión y calcula métricas finales.
        Retorna el diccionario de sesión listo para guardar.
        """
        end_time = time.time()
        duration_seconds = round(end_time - self.start_time, 2)
        
        # Cálculo de Score y Accuracy (Regla 7.1 y 7.6)
        # Score = (Hits First Try / Total Notes) * 100
        if self.total_notes > 0:
            accuracy_percent = (self.hits_first_try / self.total_notes) * 100
        else:
            accuracy_percent = 0.0
            
        score = int(accuracy_percent) # Score entero para UI
        
        session_id = f"sess_{int(end_time)}"
        
        return {
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "song_title": self.song_name,
            "metrics": {
                "score": score,
                "accuracy_percent": round(accuracy_percent, 2),
                "total_notes": self.total_notes,
                "hits_first_try": self.hits_first_try,
                "total_misses": self.total_misses,
                "duration_seconds": duration_seconds
            },
            "is_completed": True
        }
