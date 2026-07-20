import json
from datetime import datetime
from pathlib import Path

SESSIONS_DIR = Path("sessions")
SESSIONS_DIR.mkdir(exist_ok=True)

def get_all_sessions():
    sessions = []
    for file in SESSIONS_DIR.glob("*.json"):
        try:
            with open(file, "r", encoding="utf-8") as f:
                data = json.load(f)
                sessions.append({
                    "id": data.get("id", file.stem),
                    "title": data.get("title", "Sesiune Fără Titlu"),
                    "updated_at": data.get("updated_at", "")
                })
        except Exception as e:
            print(f"[EROARE] Nu s-a putut citi sesiunea {file.name}: {e}")
            
    sessions.sort(key=lambda x: x["updated_at"], reverse=True)
    return sessions

def load_session(session_id):
    file_path = SESSIONS_DIR / f"{session_id}.json"
    if not file_path.exists():
        return None
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"[EROARE] Nu s-a putut încărca sesiunea {session_id}: {e}")
        return None

def save_session(session_id, title, messages, metrics):
    file_path = SESSIONS_DIR / f"{session_id}.json"
    data = {
        "id": session_id,
        "title": title,
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "messages": messages,
        "metrics": metrics  # Aici păstrăm tokenii, timpii de răspuns și viteza (t/s)
    }
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        return True
    except Exception as e:
        print(f"[EROARE] Nu s-a putut salva sesiunea pe disc: {e}")
        return False

def create_new_session_id():
    return datetime.now().strftime("ses_%Y%m%d_%H%M%S")

def delete_session(session_id):
    file_path = SESSIONS_DIR / f"{session_id}.json"
    if file_path.exists():
        file_path.unlink()