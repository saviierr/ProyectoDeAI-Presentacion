import json
import os
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any

DATA_FILE = "data/users.json"

class DataManager:
    def __init__(self, data_file: str = DATA_FILE):
        self.data_file = data_file
        self.users = self._load_data()

    def _load_data(self) -> Dict[str, Any]:
        """Carga los datos del archivo JSON. Si no existe, retorna estructura vacía."""
        if not os.path.exists(self.data_file):
            return {"users": {}}
        
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            # En caso de corrupción, iniciar vacío (backup idealmente se manejaría aquí)
            return {"users": {}}

    def _save_data(self):
        """Guarda los datos en el archivo JSON."""
        # Asegurar que el directorio existe
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.users, f, indent=2, ensure_ascii=False)

    def create_user(self, name: str) -> str:
        """Crea un nuevo usuario y retorna su UUID."""
        user_id = str(uuid.uuid4())
        now = datetime.now().isoformat()
        
        self.users["users"][user_id] = {
            "profile": {
                "name": name,
                "created_at": now
            },
            "stats": { # Cache de estadísticas para acceso rápido
                "total_sessions": 0,
                "global_accuracy": 0.0,
                "level": "Principiante"
            },
            "history": []
        }
        self._save_data()
        return user_id

    def get_all_users(self) -> Dict[str, str]:
        """Retorna un diccionario {user_id: name} para el selector."""
        return {uid: data["profile"]["name"] 
                for uid, data in self.users["users"].items()}

    def get_user_data(self, user_id: str) -> Optional[Dict]:
        """Retorna los datos completos de un usuario."""
        return self.users["users"].get(user_id)

    def save_session(self, user_id: str, session_data: Dict):
        """
        Guarda una nueva sesión en el historial del usuario y actualiza estadísticas.
        
        Args:
            user_id: UUID del usuario.
            session_data: Diccionario con datos de la sesión (score, accuracy, etc).
        """
        if user_id not in self.users["users"]:
            return

        # 1. Agregar al historial
        self.users["users"][user_id]["history"].append(session_data)
        
        # 2. Recalcular Estadísticas Globales (Stats Cache)
        history = self.users["users"][user_id]["history"]
        total_sessions = len(history)
        
        # Global Accuracy: Promedio de todas las sesiones (Regla 7.2)
        total_acc = sum(s.get("metrics", {}).get("accuracy_percent", 0) for s in history)
        global_acc = total_acc / total_sessions if total_sessions > 0 else 0.0
        
        # Nivel: Promedio de últimas 10 sesiones (Regla 7.3)
        last_10 = history[-10:]
        acc_last_10 = sum(s.get("metrics", {}).get("accuracy_percent", 0) for s in last_10)
        level_metric = acc_last_10 / len(last_10) if last_10 else 0.0
        
        # Determinar etiqueta de nivel
        if level_metric >= 90:
            level_label = "Experto"
        elif level_metric >= 70:
            level_label = "Intermedio"
        else:
            level_label = "Principiante"

        # Actualizar Stats
        self.users["users"][user_id]["stats"] = {
            "total_sessions": total_sessions,
            "global_accuracy": round(global_acc, 2),
            "level": level_label
        }
        
        self._save_data()
