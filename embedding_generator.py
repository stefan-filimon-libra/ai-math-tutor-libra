"""
The file that generates embeddings for the files in Knowledge Base.
"""

import json
from pathlib import Path

from embeddings_client import EmbeddingsClient
from document_chunker import handle_optional_loads

def generate_and_save_embeddings(output_embeddings_file = "embeddings.json"):
    output_path = Path(output_embeddings_file)

    if output_path.exists():
        print(f"[INFO] Fisierul {output_embeddings_file} exista deja.")
        try:
            with open(output_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[WARNING] Fisierul existent nu a putut fi citit: {e}. Se regenereaza...")
        
    print("[INFO] Generam chunk-uri...")


    try:
        chunks = handle_optional_loads()
    except Exception as e:
        print(f"[ERROR] Nu s-au putut prelua chunk-urile: {e}")
        return []

    if not chunks:
        print("[INFO] Nu au fost gasite chunk-uri pentru embedding.")
        return []
    
    client = EmbeddingsClient()
    embedded_data = []

    print(f"[INFO] Generam embeddings pentru {len(chunks)} chunk-uri.")

    for item in chunks:
        try:
            chunk_text = item.get("content", "")
            if not chunk_text:
                continue

            chunk_idx = item.get("chunk_index", 0) + 1
            print(f"Procesăm chunk-ul {chunk_idx} din {len(chunks)}...")

            vector = client.get_embedding(chunk_text)

            if not vector:
                print(f"[WARNING] API-ul nu a returnat un vector pentru chunk-ul {chunk_idx}.")
                continue

            embedded_data.append({
                "document_id": item.get("document_id"),
                "chunk_index": item.get("chunk_index"),
                "content": chunk_text,
                "embedding": vector
            })
        except Exception as e:
            print(f"[ERROR] Eroare la generarea embedding-ului pentru un chunk: {e}.")

    try:
        with open(output_embeddings_file, "w", encoding="utf-8") as f:
            json.dump(embedded_data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"[ERROR] Nu s-a putut salva fisierul de embeddings pe disc: {e}")

    return embedded_data