"""
Handles knowledge files where always_load is false in the JSON registry.
Function chunk_text is splitting text in chunks of size CHUNK_SIZE.
"""

from pathlib import Path
import json
from config import CHUNK_SIZE


def chunk_text(text, chunk_size):
    try:
        if chunk_size <= 0:
            chunk_size = 50
        words = str(text).split()
        return [
            " ".join(words[i : i + chunk_size])
            for i in range(0, len(words), chunk_size)
        ]
    except Exception as e:
        print(f"[ERROR] Eroare la generarea chunk-urilor in functia chunk_text: {e}")
        return []


def handle_optional_loads():
    optional_sections = []

    facts_path = "knowledge/facts/"
    facts_registry_path = Path("knowledge/facts/registry.json")

    try:
        with open(facts_registry_path, encoding="utf-8") as f:
            facts_registry = json.load(f)
    except Exception as e:
        print(f"[ERROR] Eroare la citirea fisierului {facts_registry_path}: {e}")
        facts_registry = []

    for object in facts_registry:
        try:
            if object.get("always_load") is False:
                doc_id = object.get("id")

                if not doc_id:
                    print("[WARNING] Un element din facts_registry nu contine un id.")

                md_file = Path(facts_path) / f"{doc_id}.md"

                if not md_file.exists():
                    print(f"[ERROR] Fisierul '{md_file}' nu exista pe disc.")
                    continue

                with open(md_file, encoding="utf-8") as f:
                    content = f.read()

                chunks = chunk_text(content, CHUNK_SIZE)

                for chunk in chunks:
                    optional_sections.append(
                        {
                            "document_id": object.get("id"),
                            "chunk_index": len(optional_sections),
                            "content": chunk,
                        }
                    )
        except Exception as e:
            print(f"[ERROR] Eroare la procesarea fisierului din facts: {e}")

    procedure_path = "knowledge/procedures/"
    procedure_registry_path = Path("knowledge/procedures/registry.json")

    try:
        with open(procedure_registry_path, encoding="utf-8") as f:
            procedure_registry = json.load(f)
    except Exception as e:
        print(f"[ERROR] Eroare la citirea fișierului {procedure_registry_path}: {e}")
        procedure_registry = []

    for object in procedure_registry:
        try:
            if object.get("always_load") is False:
                doc_id = object.get("id")

                if not doc_id:
                    print(
                        "[WARNING] Un element din procedure_registry nu contine un id."
                    )
                    continue

                md_file = Path(procedure_path) / f"{object.get('id')}.md"

                if not md_file.exists():
                    print(f"[ERROR] Fisierul '{md_file}' nu exista pe disc.")
                    continue

                with open(md_file, encoding="utf-8") as f:
                    content = f.read()

                chunks = chunk_text(content, CHUNK_SIZE)
                for chunk in chunks:
                    optional_sections.append(
                        {
                            "document_id": object.get("id"),
                            "chunk_index": len(optional_sections),
                            "content": chunk,
                        }
                    )
        except Exception as e:
            print(f"Eroare la procesarea fisierului din facts: {e}")

    return optional_sections
