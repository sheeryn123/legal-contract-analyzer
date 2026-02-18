import pytest
from app.nlp.risk_scorer import RiskScorer


class TestRiskScorer:

    def setup_method(self):
        self.scorer = RiskScorer()

    def test_score_termination_high_risk(self):
        text = "Either party may terminate this Agreement at any time for any reason without cause, effective immediately upon breach."
        result = self.scorer.score_clause(text, "termination")
        assert result["score"] > 0
        assert result["level"] in ("low", "medium", "high", "critical")
        assert len(result["factors"]) >= 1

    def test_score_termination_low_risk(self):
        text = "This Agreement may be terminated by mutual written consent of both parties."
        result = self.scorer.score_clause(text, "termination")
        assert result["score"] >= 0

    def test_score_liability_unlimited(self):
        text = "There is unlimited liability and no cap or limitation on total liability for any damages under this Agreement."
        result = self.scorer.score_clause(text, "liability")
        assert result["score"] > 3.0
        assert any(f["severity"] in ("high", "critical") for f in result["factors"])

    def test_score_liability_consequential(self):
        text = "Liability shall include but not be limited to consequential, indirect, and special damages."
        result = self.scorer.score_clause(text, "liability")
        assert result["score"] > 0
        assert len(result["factors"]) >= 1

    def test_score_indemnification_broad(self):
        text = "Contractor shall indemnify and hold harmless against any and all claims, losses, damages, liabilities arising from any cause."
        result = self.scorer.score_clause(text, "indemnification")
        assert result["score"] > 0
        assert len(result["factors"]) >= 1

    def test_score_confidentiality_perpetual(self):
        text = "Confidentiality obligations shall survive termination and continue in perpetuity. All information shall be kept confidential indefinitely."
        result = self.scorer.score_clause(text, "confidentiality")
        assert result["score"] > 0

    def test_score_ip_full_assignment(self):
        text = "Contractor hereby assigns all right, title, and interest in and to all work product. All deliverables are deemed work-for-hire."
        result = self.scorer.score_clause(text, "intellectual_property")
        assert result["score"] > 0
        assert len(result["factors"]) >= 1

    def test_score_non_compete_broad(self):
        text = "For a period of 5 years following termination, Contractor shall not directly or indirectly compete with Company worldwide in any market."
        result = self.scorer.score_clause(text, "non_compete")
        assert result["score"] > 3.0

    def test_score_warranty_as_is(self):
        text = "Services provided as-is without warranty of any kind. All implied warranties of merchantability are disclaimed."
        result = self.scorer.score_clause(text, "warranty")
        assert result["score"] > 0

    def test_score_payment_late_fees(self):
        text = "Late payment penalty of 2% per month interest at the maximum rate allowed."
        result = self.scorer.score_clause(text, "payment")
        assert result["score"] > 0

    def test_score_general_clause(self):
        text = "This is a general provision about miscellaneous matters."
        result = self.scorer.score_clause(text, "general")
        assert result["score"] == 0.0
        assert result["level"] == "low"

    def test_score_empty_text(self):
        result = self.scorer.score_clause("", "liability")
        assert result["score"] == 0.0
        assert result["level"] == "low"
        assert len(result["factors"]) == 0

    def test_score_contract_overall(self):
        clauses = [
            {"text": "Either party may terminate at any time for any reason.", "clause_type": "termination"},
            {"text": "Unlimited liability for all damages.", "clause_type": "liability"},
            {"text": "Standard confidentiality provisions apply.", "clause_type": "confidentiality"},
        ]
        result = self.scorer.score_contract(clauses)
        assert "overall_score" in result
        assert "risk_level" in result
        assert "clause_scores" in result
        assert "summary" in result
        assert len(result["clause_scores"]) == 3

    def test_score_contract_empty(self):
        result = self.scorer.score_contract([])
        assert result["overall_score"] == 0.0
        assert result["risk_level"] == "low"

    def test_risk_level_classification(self):
        assert self.scorer._score_to_level(9.0) == "critical"
        assert self.scorer._score_to_level(6.0) == "high"
        assert self.scorer._score_to_level(4.0) == "medium"
        assert self.scorer._score_to_level(1.0) == "low"

    def test_get_recommendations(self):
        clauses = [
            {"text": "Unlimited liability for all damages and no limitation.", "clause_type": "liability"},
            {"text": "Full assignment of all right, title, and interest in IP.", "clause_type": "intellectual_property"},
        ]
        risk_result = self.scorer.score_contract(clauses)
        recommendations = self.scorer.get_recommendations(risk_result)
        assert isinstance(recommendations, list)

    def test_custom_rules(self):
        custom_rules = [
            {
                "name": "Custom data retention rule",
                "clause_type": "confidentiality",
                "pattern": r"retain\w*\s+(?:data|records)\s+(?:for|indefinitely)",
                "risk_weight": 2.0,
                "severity": "high",
                "explanation": "Custom data retention concern",
            }
        ]
        scorer = RiskScorer(custom_rules=custom_rules)
        text = "Company shall retain data indefinitely and maintain records for compliance."
        result = scorer.score_clause(text, "confidentiality")
        assert result["score"] > 0

    def test_factor_has_required_fields(self):
        text = "Either party may terminate at any time for any reason without cause."
        result = self.scorer.score_clause(text, "termination")
        for factor in result["factors"]:
            assert "name" in factor
            assert "severity" in factor
            assert "explanation" in factor
            assert "weight" in factor
