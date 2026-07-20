"""
Handles knowledge files where always_load is false in the JSON registry.
Function chunk_text is splitting text in chunks of size CHUNK_SIZE.
"""

import json
import logging
from pathlib import Path
from config import CHUNK_SIZE

logger = logging.getLogger(__name__)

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
        logger.error(f"Eroare la generarea chunk-urilor în funcția chunk_text: {e}")
        return []


def handle_optional_loads():
    optional_sections = []

    facts_path = "knowledge/facts/"
    facts_registry_path = Path("knowledge/facts/registry.json")

    try:
        with open(facts_registry_path, encoding="utf-8") as f:
            facts_registry = json.load(f)
    except Exception as e:
        logger.error(f"Eroare la citirea fișierului {facts_registry_path}: {e}")
        facts_registry = []

    for object in facts_registry:
        try:
            if object.get("always_load") is False:
                doc_id = object.get("id")

                if not doc_id:
                    logger.warning("Un element din facts_registry nu conține un ID. Se trece peste.")
                    continue

                md_file = Path(facts_path) / f"{doc_id}.md"

                if not md_file.exists():
                    logger.error(f"Fișierul '{md_file}' specificat în registru nu există pe disc.")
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
            logger.error(f"Eroare la procesarea fișierului din facts: {e}")

    procedure_path = "knowledge/procedures/"
    procedure_registry_path = Path("knowledge/procedures/registry.json")

    try:
        with open(procedure_registry_path, encoding="utf-8") as f:
            procedure_registry = json.load(f)
    except Exception as e:
        logger.error(f"Eroare la citirea fișierului {procedure_registry_path}: {e}")
        procedure_registry = []

    for object in procedure_registry:
        try:
            if object.get("always_load") is False:
                doc_id = object.get("id")

                if not doc_id:
                    logger.warning("Un element din procedure_registry nu conține un ID. Se trece peste.")
                    continue

                md_file = Path(procedure_path) / f"{object.get('id')}.md"

                if not md_file.exists():
                    logger.error(f"Fișierul '{md_file}' specificat în registru nu există pe disc.")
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
            logger.error(f"Eroare la procesarea fișierului din procedures: {e}")

    return optional_sections