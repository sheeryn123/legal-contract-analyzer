import numpy as np
from typing import Dict, List, Optional, Tuple
from sklearn.metrics.pairwise import cosine_similarity


class ClauseSimilarity:
    """Computes semantic similarity between contract clauses using sentence embeddings."""

    _instance: Optional["ClauseSimilarity"] = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _load_model(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                from app.config import settings
                self._model = SentenceTransformer(settings.SENTENCE_TRANSFORMER_MODEL)
            except Exception:
                self._model = None

    def encode_text(self, text: str) -> Optional[List[float]]:
        self._load_model()
        if self._model is None:
            return self._fallback_encode(text)
        try:
            embedding = self._model.encode(text, show_progress_bar=False)
            return embedding.tolist()
        except Exception:
            return self._fallback_encode(text)

    def encode_texts(self, texts: List[str]) -> List[List[float]]:
        self._load_model()
        if self._model is None:
            return [self._fallback_encode(t) for t in texts]
        try:
            embeddings = self._model.encode(texts, show_progress_bar=False, batch_size=32)
            return embeddings.tolist()
        except Exception:
            return [self._fallback_encode(t) for t in texts]

    def compute_similarity(self, text_a: str, text_b: str) -> float:
        emb_a = self.encode_text(text_a)
        emb_b = self.encode_text(text_b)
        if emb_a is None or emb_b is None:
            return self._jaccard_similarity(text_a, text_b)
        sim = cosine_similarity([emb_a], [emb_b])[0][0]
        return float(max(0.0, min(1.0, sim)))

    def find_matching_clauses(
        self,
        source_clauses: List[Dict],
        target_clauses: List[Dict],
        threshold: float = 0.5,
    ) -> List[Dict]:
        if not source_clauses or not target_clauses:
            return []

        source_texts = [c.get("text", "") for c in source_clauses]
        target_texts = [c.get("text", "") for c in target_clauses]

        source_embeddings = self.encode_texts(source_texts)
        target_embeddings = self.encode_texts(target_texts)

        sim_matrix = cosine_similarity(source_embeddings, target_embeddings)

        matches = []
        used_targets = set()

        sorted_pairs = []
        for i in range(len(source_clauses)):
            for j in range(len(target_clauses)):
                sorted_pairs.append((i, j, sim_matrix[i][j]))
        sorted_pairs.sort(key=lambda x: x[2], reverse=True)

        used_sources = set()
        for src_idx, tgt_idx, score in sorted_pairs:
            if src_idx in used_sources or tgt_idx in used_targets:
                continue
            if score < threshold:
                break

            matches.append({
                "source_index": src_idx,
                "target_index": tgt_idx,
                "source_clause": source_clauses[src_idx],
                "target_clause": target_clauses[tgt_idx],
                "similarity_score": float(score),
                "is_same_type": (
                    source_clauses[src_idx].get("clause_type")
                    == target_clauses[tgt_idx].get("clause_type")
                ),
            })
            used_sources.add(src_idx)
            used_targets.add(tgt_idx)

        unmatched_sources = [
            i for i in range(len(source_clauses)) if i not in used_sources
        ]
        for idx in unmatched_sources:
            matches.append({
                "source_index": idx,
                "target_index": None,
                "source_clause": source_clauses[idx],
                "target_clause": None,
                "similarity_score": 0.0,
                "status": "removed",
            })

        unmatched_targets = [
            i for i in range(len(target_clauses)) if i not in used_targets
        ]
        for idx in unmatched_targets:
            matches.append({
                "source_index": None,
                "target_index": idx,
                "source_clause": None,
                "target_clause": target_clauses[idx],
                "similarity_score": 0.0,
                "status": "added",
            })

        return matches

    def cluster_similar_clauses(
        self, clauses: List[Dict], threshold: float = 0.75
    ) -> List[List[int]]:
        if not clauses:
            return []

        texts = [c.get("text", "") for c in clauses]
        embeddings = self.encode_texts(texts)
        sim_matrix = cosine_similarity(embeddings)

        n = len(clauses)
        visited = set()
        clusters = []

        for i in range(n):
            if i in visited:
                continue
            cluster = [i]
            visited.add(i)
            for j in range(i + 1, n):
                if j not in visited and sim_matrix[i][j] >= threshold:
                    cluster.append(j)
                    visited.add(j)
            clusters.append(cluster)

        return clusters

    def _fallback_encode(self, text: str) -> List[float]:
        words = text.lower().split()
        vocab = {}
        for w in words:
            if w not in vocab:
                vocab[w] = len(vocab)
        dim = 384
        vec = [0.0] * dim
        for w in words:
            idx = hash(w) % dim
            vec[idx] += 1.0
        norm = max(np.linalg.norm(vec), 1e-8)
        return [v / norm for v in vec]

    def _jaccard_similarity(self, text_a: str, text_b: str) -> float:
        set_a = set(text_a.lower().split())
        set_b = set(text_b.lower().split())
        if not set_a and not set_b:
            return 1.0
        intersection = set_a & set_b
        union = set_a | set_b
        return len(intersection) / max(len(union), 1)
