"""
The file that generates embeddings for the files in Knowledge Base.
"""

import json
import logging
from pathlib import Path

from embeddings_client import EmbeddingsClient
from document_chunker import handle_optional_loads

logger = logging.getLogger(__name__)

def generate_and_save_embeddings(output_embeddings_file="embeddings.json"):
    output_path = Path(output_embeddings_file)

    if output_path.exists():
        logger.info(f"Fișierul {output_embeddings_file} există deja.")
        try:
            with open(output_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.warning(
                f"Fișierul existent nu a putut fi citit ({e}). Se regenerează de la zero..."
            )

    logger.info("Generăm chunk-urile din baza de cunoștințe...")

    try:
        chunks = handle_optional_loads()
    except Exception as e:
        logger.error(f"Nu s-au putut prelua chunk-urile: {e}")
        return []

    if not chunks:
        logger.info("Nu au fost găsite chunk-uri opționale pentru embedding.")
        return []

    client = EmbeddingsClient()
    embedded_data = []

    logger.info(f"Generăm embeddings pentru {len(chunks)} chunk-uri...")

    for item in chunks:
        try:
            chunk_text = item.get("content", "")
            if not chunk_text:
                continue

            chunk_idx = item.get("chunk_index", 0) + 1
            logger.info(f"Procesăm chunk-ul {chunk_idx} din {len(chunks)}...")

            vector = client.get_embedding(chunk_text)

            if not vector:
                logger.warning(f"API-ul nu a returnat un vector valid pentru chunk-ul {chunk_idx}.")
                continue

            embedded_data.append(
                {
                    "document_id": item.get("document_id"),
                    "chunk_index": item.get("chunk_index"),
                    "content": chunk_text,
                    "embedding": vector,
                }
            )
        except Exception as e:
            logger.error(f"Eroare la generarea embedding-ului pentru un chunk: {e}")

    try:
        with open(output_embeddings_file, "w", encoding="utf-8") as f:
            json.dump(embedded_data, f, ensure_ascii=False, indent=4)
        logger.info(f"Au fost salvate cu succes {len(embedded_data)} embedding-uri în {output_embeddings_file}.")
    except Exception as e:
        logger.error(f"Nu s-a putut salva fișierul de embeddings pe disc: {e}")

    return embedded_data