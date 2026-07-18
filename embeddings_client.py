"""
A class that creates the embeddings for any text (get_embedding function).
Calculates the similarity of the concepts with cosine_similarity.
Searches the Knowledge Base for embeddings similar to the user input.
"""

import requests
from pathlib import Path
import json

from config import EMBEDDINGS_MODEL, EMBEDDINGS_ENDPOINT, EMBEDDING_PATH


class EmbeddingsClient:
    def get_embedding(self, text: str) -> list[float]:
        response = requests.post(
            EMBEDDINGS_ENDPOINT, json={"model": EMBEDDINGS_MODEL, "input": text}
        )

        if not response.ok:
            print("STATUS:", response.status_code)
            print("BODY:", response.text)

        response.raise_for_status()
        return response.json()["embeddings"][0]

    def cosine_similarity(self, vec1: list[float], vec2: list[float]) -> float:
        """
        Computes the cosine similarity between two embedding vectors.

        Returns a float in the range [-1, 1]:
        1.0 - vectors are semantically identical
        0.0 - vectors are unrelated
        -1.0 - vectors are semantically opposite

        General interpretation:
        > 0.9      very similar
        0.7 - 0.9  similar
        0.5 - 0.7  somewhat related
        < 0.5      likely unrelated

        """
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = sum(a**2 for a in vec1) ** 0.5
        magnitude2 = sum(b**2 for b in vec2) ** 0.5
        return dot_product / (magnitude1 * magnitude2)

    def semantic_search(
        self, user_question: str, top_n: int = 3, min_similarity: float = 0.5
    ):
        try:
            emb_path = Path(EMBEDDING_PATH)
            if not emb_path.exists():
                print(
                    f"[ERROR] Fisierul de embeddings nu a fost gasit la calea: {EMBEDDING_PATH}"
                )
                return []

            with open(emb_path, "r", encoding="utf-8") as f:
                knowledge_base = json.load(f)
        except Exception as e:
            print(f"[ERROR] Nu s-a putut citi sau parsa fisierul de embeddings: {e}")
            return []

        if not knowledge_base:
            print(
                "[INFO] Baza de cunostinte (embeddings) este goala sau nu are formatul corect."
            )
            return []

        try:
            question_vector = self.get_embedding(user_question)
            if not question_vector:
                print(
                    "[ERROR] API-ul nu a returnat un vector valid pentru intrebarea utilizatorului."
                )
                return []
        except Exception as e:
            print(f"[ERROR] Nu s-a putut genera embedding-ul pentru intrebare: {e}")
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
                print(
                    f"[ERROR] Eroare la calculul similaritatii pentru un chunk (doc_id: {item.get('document_id')}): {e}."
                )

        try:
            results.sort(key=lambda x: x["similarity"], reverse=True)
            top_results = results[:top_n]
            print(f"[SUCCESS] Number of relevant chunks: {len(top_results)}")
            return top_results
        except Exception as e:
            print(f"[ERROR] Eroare la sortarea rezultatelor semantice: {e}")
            return results[:top_n] if results else []
