import pytest
from app.nlp.clause_similarity import ClauseSimilarity


class TestClauseSimilarity:

    def setup_method(self):
        self.similarity = ClauseSimilarity()

    def test_identical_text_similarity(self):
        text = "Either party may terminate this agreement upon written notice."
        score = self.similarity.compute_similarity(text, text)
        assert score > 0.95

    def test_similar_text_high_score(self):
        text_a = "Either party may terminate this agreement upon 30 days written notice."
        text_b = "Any party may terminate this agreement upon 60 days written notice."
        score = self.similarity.compute_similarity(text_a, text_b)
        assert score > 0.5

    def test_different_text_low_score(self):
        text_a = "Payment shall be made within 30 days of invoice."
        text_b = "The governing law shall be the State of California."
        score = self.similarity.compute_similarity(text_a, text_b)
        assert score < 0.8

    def test_encode_text(self):
        embedding = self.similarity.encode_text("This is a test sentence.")
        assert embedding is not None
        assert isinstance(embedding, list)
        assert len(embedding) > 0

    def test_encode_texts_batch(self):
        texts = [
            "First sentence about termination.",
            "Second sentence about payment.",
            "Third sentence about confidentiality.",
        ]
        embeddings = self.similarity.encode_texts(texts)
        assert len(embeddings) == 3
        for emb in embeddings:
            assert isinstance(emb, list)
            assert len(emb) > 0

    def test_find_matching_clauses(self):
        source = [
            {"text": "Termination upon 30 days notice.", "clause_type": "termination"},
            {"text": "All information shall remain confidential.", "clause_type": "confidentiality"},
        ]
        target = [
            {"text": "Termination upon 60 days written notice.", "clause_type": "termination"},
            {"text": "Confidential information shall be protected.", "clause_type": "confidentiality"},
            {"text": "New payment clause with monthly billing.", "clause_type": "payment"},
        ]
        matches = self.similarity.find_matching_clauses(source, target, threshold=0.3)
        assert len(matches) >= 2

        matched_sources = [m for m in matches if m.get("source_clause") is not None and m.get("target_clause") is not None]
        assert len(matched_sources) >= 1

    def test_find_matching_clauses_unmatched(self):
        source = [
            {"text": "Standard termination clause.", "clause_type": "termination"},
        ]
        target = [
            {"text": "Completely new indemnification requirement.", "clause_type": "indemnification"},
        ]
        matches = self.similarity.find_matching_clauses(source, target, threshold=0.8)
        has_added = any(m.get("status") == "added" for m in matches)
        has_removed = any(m.get("status") == "removed" for m in matches)
        assert has_added or has_removed or len(matches) >= 1

    def test_find_matching_empty_source(self):
        matches = self.similarity.find_matching_clauses(
            [], [{"text": "Some clause.", "clause_type": "general"}]
        )
        assert matches == []

    def test_cluster_similar_clauses(self):
        clauses = [
            {"text": "Terminate the agreement with notice."},
            {"text": "Termination upon written notice."},
            {"text": "Payment of $10,000 per month."},
            {"text": "Monthly fee of $10,000 payable."},
        ]
        clusters = self.similarity.cluster_similar_clauses(clauses, threshold=0.5)
        assert isinstance(clusters, list)
        assert len(clusters) >= 1

        all_indices = []
        for cluster in clusters:
            all_indices.extend(cluster)
        assert sorted(all_indices) == list(range(len(clauses)))

    def test_cluster_empty(self):
        clusters = self.similarity.cluster_similar_clauses([])
        assert clusters == []

    def test_similarity_score_bounds(self):
        score = self.similarity.compute_similarity(
            "Short text.", "Another different text entirely about something else."
        )
        assert 0.0 <= score <= 1.0

    def test_jaccard_fallback(self):
        score = self.similarity._jaccard_similarity(
            "the quick brown fox", "the quick brown fox"
        )
        assert score == 1.0

        score = self.similarity._jaccard_similarity(
            "the quick brown fox", "a slow red dog"
        )
        assert 0.0 <= score < 0.5

    def test_jaccard_empty(self):
        score = self.similarity._jaccard_similarity("", "")
        assert score == 1.0
