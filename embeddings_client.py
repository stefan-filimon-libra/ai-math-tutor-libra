"""
A class that creates the embeddings for any text (get_embedding function).
Calculates the similarity of the concepts with cosine_similarity.
Searches the Knowledge Base for embeddings similar to the user input.
"""

import json
import logging
import requests
from pathlib import Path

from config import EMBEDDINGS_MODEL, EMBEDDINGS_ENDPOINT, EMBEDDING_PATH

logger = logging.getLogger(__name__)


class EmbeddingsClient:
    def get_embedding(self, text: str) -> list[float]:
        try:
            response = requests.post(
                EMBEDDINGS_ENDPOINT, json={"model": EMBEDDINGS_MODEL, "input": text}, timeout=15
            )
            if not response.ok:
                logger.error(f"Eroare API Embeddings - Status: {response.status_code} | Body: {response.text}")
            response.raise_for_status()
            return response.json()["embeddings"][0]
        except Exception as e:
            logger.error(f"Eroare de rețea sau interogare la generarea embedding-ului: {e}")
            return []

    def cosine_similarity(self, vec1: list[float], vec2: list[float]) -> float:
        """
        Computes the cosine similarity between two embedding vectors.
        Returns a float in the range [-1, 1].
        """
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = sum(a**2 for a in vec1) ** 0.5
        magnitude2 = sum(b**2 for b in vec2) ** 0.5
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        return dot_product / (magnitude1 * magnitude2)

    def semantic_search(
        self, user_question: str, top_n: int = 3, min_similarity: float = 0.5
    ):
        try:
            emb_path = Path(EMBEDDING_PATH)
            if not emb_path.exists():
                logger.error(
                    f"Fișierul de embeddings nu a fost găsit la calea: {EMBEDDING_PATH}"
                )
                return []

            with open(emb_path, "r", encoding="utf-8") as f:
                knowledge_base = json.load(f)
        except Exception as e:
            logger.error(f"Nu s-a putut citi sau parsa fișierul de embeddings: {e}")
            return []

        if not knowledge_base:
            logger.info("Baza de cunoștințe (embeddings) este goală.")
            return []

        try:
            question_vector = self.get_embedding(user_question)
            if not question_vector:
                logger.error("API-ul nu a returnat un vector valid pentru întrebarea utilizatorului.")
                return []
        except Exception as e:
            logger.error(f"Nu s-a putut genera embedding-ul pentru întrebare: {e}")
            return []

        results = []

        for item in knowledge_base:
            try:
                chunk_vector = item.get("embedding")
                if not chunk_vector:
                    continue
                score = self.cosine_similarity(question_vector, chunk_vector)

                if score >= min_similarity:
                    results.append(
                        {
                            "document_id": item.get("document_id"),
                            "chunk_index": item.get("chunk_index"),
                            "similarity": round(score, 4),
                            "content": item.get("content"),
                        }
                    )
            except Exception as e:
                logger.error(
                    f"Eroare la calculul similarității pentru chunk (doc_id: {item.get('document_id')}): {e}"
                )

        try:
            results.sort(key=lambda x: x["similarity"], reverse=True)
            top_results = results[:top_n]
            logger.info(f"Semantic Search: Au fost găsite {len(top_results)} chunk-uri relevante.")
            return top_results
        except Exception as e:
            logger.error(f"Eroare la sortarea rezultatelor semantice: {e}")
            return results[:top_n] if results else []