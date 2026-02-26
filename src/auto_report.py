import json
import os
from datetime import datetime
from collections import defaultdict

USERS_FILE = "data/users.json"
REPORTS_DIR = "reports"

def load_data():
    if not os.path.exists(USERS_FILE):
        print(f"Error: No se encontró el archivo {USERS_FILE}")
        return None
    with open(USERS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def generate_suggestions(stats, history):
    suggestions = []
    
    # Análisis de precisión global
    if stats.get('global_accuracy', 0) < 50:
        suggestions.append("- 🎯 **Precisión baja:** Te recomendamos practicar canciones lentas primero y asegurarte de posicionar bien la cámara.")
    elif stats.get('global_accuracy', 0) > 90:
        suggestions.append("- 🌟 **¡Excelente precisión!** Intenta desafiarte con canciones personalizadas (archivos MIDI) más rápidas.")

    # Análisis por canción
    song_accuracy = defaultdict(list)
    for session in history:
        acc = session.get('metrics', {}).get('accuracy_percent', 0)
        song_accuracy[session['song_title']].append(acc)

    weakest_song = None
    lowest_avg = 100

    for song, accuracies in song_accuracy.items():
        avg = sum(accuracies) / len(accuracies)
        if avg < lowest_avg and avg < 70:
            lowest_avg = avg
            weakest_song = song

    if weakest_song:
        suggestions.append(f"- 🎵 **Práctica Específica:** Hemos notado que tu precisión baja en **\"{weakest_song}\"** ({lowest_avg:.1f}%). ¡Dedícale unas cuantas sesiones más!")
    else:
        suggestions.append("- ✨ **Consistencia:** Mantienes un buen ritmo en todas las canciones recientes. ¡Sigue así!")

    return suggestions

def generate_report(user_id, data):
    profile = data.get('profile', {})
    stats = data.get('stats', {})
    history = data.get('history', [])
    
    name = profile.get('name', 'Estudiante Desconocido')
    
    # Calcular totales
    total_hits = sum(s.get('metrics', {}).get('hits_first_try', 0) for s in history)
    total_misses = sum(s.get('metrics', {}).get('total_misses', 0) for s in history)

    # Últimas 5 sesiones
    recent_history = history[-5:][::-1]

    # Generar contenido Markdown
    md_content = f"# Reporte de Rendimiento: {name}\n\n"
    md_content += f"> Fecha de generación: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    
    md_content += "## 1. Resumen de KPIs\n"
    md_content += f"- **Nivel Actual:** {stats.get('level', 'N/A')}\n"
    md_content += f"- **Precisión Global:** {stats.get('global_accuracy', 0)}%\n"
    md_content += f"- **Total de Sesiones Estudiadas:** {stats.get('total_sessions', 0)}\n\n"

    md_content += "## 2. Totales Acumulados\n"
    md_content += f"- **Aciertos (Hits):** {total_hits} notas tocadas perfectamente al primer intento.\n"
    md_content += f"- **Errores (Misses):** {total_misses} notas equivocadas.\n\n"

    md_content += "## 3. Propuestas de Mejora Automáticas\n"
    suggestions = generate_suggestions(stats, history)
    for sug in suggestions:
        md_content += f"{sug}\n"
    md_content += "\n"

    md_content += "## 4. Historial Reciente (Últimas 5 sesiones)\n"
    if recent_history:
        md_content += "| Fecha | Canción | Score | Precisión | Duración |\n"
        md_content += "|-------|---------|-------|-----------|----------|\n"
        for session in recent_history:
            dt = datetime.fromisoformat(session['timestamp']).strftime('%Y-%m-%d %H:%M')
            song = session['song_title']
            metrics = session.get('metrics', {})
            score = metrics.get('score', 0)
            acc = metrics.get('accuracy_percent', 0)
            dur = metrics.get('duration_seconds', 0)
            md_content += f"| {dt} | {song} | {score} | {acc}% | {dur}s |\n"
    else:
        md_content += "*No hay sesiones recientes registradas.*\n"

    # Guardar archivo
    os.makedirs(REPORTS_DIR, exist_ok=True)
    filename = f"{REPORTS_DIR}/reporte_{name.lower().replace(' ', '_')}_{user_id[:8]}.md"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(md_content)
    
    print(f"✅ Reporte generado: {filename}")

def main():
    print("Iniciando generación de reportes automáticos...")
    data = load_data()
    if not data or 'users' not in data:
        print("No se encontraron usuarios para reportar.")
        return

    users = data['users']
    if not users:
        print("La base de datos de usuarios está vacía.")
        return

    for user_id, user_data in users.items():
        generate_report(user_id, user_data)
        
    print(f"🎉 Proceso finalizado. Se generaron {len(users)} reportes en la carpeta '{REPORTS_DIR}/'.")

if __name__ == "__main__":
    main()
