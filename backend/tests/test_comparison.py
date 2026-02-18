import pytest
from app.services.comparison_service import ComparisonService


class TestComparisonService:

    def setup_method(self):
        self.service = ComparisonService()

    def test_word_diffs_identical(self):
        text = "This is the same text."
        diffs = self.service.compute_word_diffs(text, text)
        changes = [d for d in diffs if d["type"] != "unchanged"]
        assert len(changes) == 0

    def test_word_diffs_addition(self):
        text_a = "This is a contract."
        text_b = "This is a very important contract."
        diffs = self.service.compute_word_diffs(text_a, text_b)
        added = [d for d in diffs if d["type"] == "added"]
        assert len(added) >= 1

    def test_word_diffs_deletion(self):
        text_a = "This very important contract is binding."
        text_b = "This contract is binding."
        diffs = self.service.compute_word_diffs(text_a, text_b)
        removed = [d for d in diffs if d["type"] == "removed"]
        assert len(removed) >= 1

    def test_word_diffs_modification(self):
        text_a = "The fee shall be $10,000 per month."
        text_b = "The fee shall be $15,000 per month."
        diffs = self.service.compute_word_diffs(text_a, text_b)
        modified = [d for d in diffs if d["type"] == "modified"]
        assert len(modified) >= 1

    def test_clause_diffs_matching(self):
        clauses_a = [
            {"text": "Either party may terminate upon 30 days notice.", "clause_type": "termination", "risk_score": 3.0, "risk_level": "medium"},
            {"text": "All information shall remain confidential.", "clause_type": "confidentiality", "risk_score": 2.0, "risk_level": "low"},
        ]
        clauses_b = [
            {"text": "Either party may terminate upon 60 days notice.", "clause_type": "termination", "risk_score": 2.0, "risk_level": "low"},
            {"text": "All information shall remain confidential.", "clause_type": "confidentiality", "risk_score": 2.0, "risk_level": "low"},
        ]
        diffs = self.service.compute_clause_diffs(clauses_a, clauses_b)
        assert len(diffs) >= 2

    def test_clause_diffs_added_clause(self):
        clauses_a = [
            {"text": "Termination upon 30 days notice.", "clause_type": "termination", "risk_score": 2.0, "risk_level": "low"},
        ]
        clauses_b = [
            {"text": "Termination upon 30 days notice.", "clause_type": "termination", "risk_score": 2.0, "risk_level": "low"},
            {"text": "New indemnification clause requiring full coverage.", "clause_type": "indemnification", "risk_score": 5.0, "risk_level": "high"},
        ]
        diffs = self.service.compute_clause_diffs(clauses_a, clauses_b)
        added = [d for d in diffs if d["status"] == "added"]
        assert len(added) >= 1

    def test_clause_diffs_removed_clause(self):
        clauses_a = [
            {"text": "Standard termination clause.", "clause_type": "termination", "risk_score": 2.0, "risk_level": "low"},
            {"text": "Confidentiality agreement for all parties.", "clause_type": "confidentiality", "risk_score": 1.0, "risk_level": "low"},
        ]
        clauses_b = [
            {"text": "Standard termination clause.", "clause_type": "termination", "risk_score": 2.0, "risk_level": "low"},
        ]
        diffs = self.service.compute_clause_diffs(clauses_a, clauses_b)
        removed = [d for d in diffs if d["status"] == "removed"]
        assert len(removed) >= 1

    def test_compare_contracts_full(self):
        text_a = "This is version one of the contract with standard terms."
        text_b = "This is version two of the contract with updated terms."
        clauses_a = [
            {"text": "Standard termination.", "clause_type": "termination", "risk_score": 2.0, "risk_level": "low"},
        ]
        clauses_b = [
            {"text": "Updated termination with longer notice.", "clause_type": "termination", "risk_score": 3.0, "risk_level": "medium"},
        ]
        result = self.service.compare_contracts(text_a, text_b, clauses_a, clauses_b)

        assert "overall_similarity" in result
        assert 0.0 <= result["overall_similarity"] <= 1.0
        assert "total_changes" in result
        assert "additions" in result
        assert "deletions" in result
        assert "modifications" in result
        assert "clause_diffs" in result
        assert "impact_summary" in result
        assert "risk_delta" in result

    def test_compare_identical_contracts(self):
        text = "Identical contract text."
        clauses = [
            {"text": "Same clause.", "clause_type": "general", "risk_score": 1.0, "risk_level": "low"},
        ]
        result = self.service.compare_contracts(text, text, clauses, clauses)
        assert result["overall_similarity"] > 0.9
        assert result["total_changes"] == 0

    def test_impact_summary_structure(self):
        clauses_a = [
            {"text": "Old liability clause with unlimited liability.", "clause_type": "liability", "risk_score": 8.0, "risk_level": "critical"},
        ]
        clauses_b = [
            {"text": "New liability clause with a reasonable cap on liability.", "clause_type": "liability", "risk_score": 3.0, "risk_level": "medium"},
        ]
        result = self.service.compare_contracts("old text", "new text", clauses_a, clauses_b)
        impact = result["impact_summary"]
        assert "critical_changes" in impact
        assert "high_changes" in impact
        assert "medium_changes" in impact
        assert "low_changes" in impact

    def test_risk_delta_structure(self):
        clauses_a = [
            {"text": "High risk clause.", "clause_type": "liability", "risk_score": 8.0, "risk_level": "critical"},
        ]
        clauses_b = [
            {"text": "Lower risk clause.", "clause_type": "liability", "risk_score": 3.0, "risk_level": "medium"},
        ]
        result = self.service.compare_contracts("old", "new", clauses_a, clauses_b)
        delta = result["risk_delta"]
        assert "overall_old" in delta
        assert "overall_new" in delta
        assert "overall_delta" in delta
        assert "by_clause_type" in delta

    def test_empty_clauses(self):
        result = self.service.compare_contracts("text a", "text b", [], [])
        assert result["clause_diffs"] == []
