import pytest
from app.nlp.clause_classifier import ClauseClassifier


class TestClauseClassifier:

    def setup_method(self):
        self.classifier = ClauseClassifier()

    def test_classify_termination(self):
        text = "Either party may terminate this Agreement upon 30 days prior written notice to the other party."
        clause_type, confidence = self.classifier.classify_clause(text)
        assert clause_type == "termination"
        assert confidence > 0.1

    def test_classify_liability(self):
        text = "The total aggregate liability of either party shall not exceed the fees paid in the prior 12 months. In no event shall either party be liable for consequential damages."
        clause_type, confidence = self.classifier.classify_clause(text)
        assert clause_type == "liability"
        assert confidence > 0.1

    def test_classify_indemnification(self):
        text = "Contractor shall indemnify, defend, and hold harmless Company from and against any and all claims, damages, losses arising from Contractor's negligence."
        clause_type, confidence = self.classifier.classify_clause(text)
        assert clause_type == "indemnification"
        assert confidence > 0.1

    def test_classify_confidentiality(self):
        text = "Each party agrees to maintain the confidentiality of all proprietary information disclosed by the other party and shall not disclose such Confidential Information to third parties."
        clause_type, confidence = self.classifier.classify_clause(text)
        assert clause_type == "confidentiality"
        assert confidence > 0.1

    def test_classify_ip(self):
        text = "All work product created under this Agreement shall be considered work-for-hire. Company shall own all intellectual property rights, title, and interest in the deliverables."
        clause_type, confidence = self.classifier.classify_clause(text)
        assert clause_type == "intellectual_property"
        assert confidence > 0.1

    def test_classify_payment(self):
        text = "Company shall pay Contractor a fee of $10,000 per month. Invoices shall be due and payable within 30 days of receipt. Late payments shall accrue interest at 1.5% per month."
        clause_type, confidence = self.classifier.classify_clause(text)
        assert clause_type == "payment"
        assert confidence > 0.1

    def test_classify_warranty(self):
        text = "The services are provided AS IS without warranty of any kind. Provider disclaims all implied warranties of merchantability and fitness for a particular purpose."
        clause_type, confidence = self.classifier.classify_clause(text)
        assert clause_type == "warranty"
        assert confidence > 0.1

    def test_classify_non_compete(self):
        text = "During the term and for a period of 2 years following termination, Contractor shall not directly or indirectly compete with Company. This non-competition covenant applies worldwide."
        clause_type, confidence = self.classifier.classify_clause(text)
        assert clause_type == "non_compete"
        assert confidence > 0.1

    def test_classify_force_majeure(self):
        text = "Neither party shall be liable for failure or delay due to causes beyond its reasonable control, including acts of God, war, pandemic, earthquake, or government action. This force majeure clause excuses performance."
        clause_type, confidence = self.classifier.classify_clause(text)
        assert clause_type == "force_majeure"
        assert confidence > 0.1

    def test_classify_dispute_resolution(self):
        text = "Any disputes arising under this Agreement shall be resolved through binding arbitration. This Agreement shall be governed by the laws of the State of Delaware."
        clause_type, confidence = self.classifier.classify_clause(text)
        assert clause_type == "dispute_resolution"
        assert confidence > 0.1

    def test_classify_assignment(self):
        text = "Neither party may assign or transfer this Agreement without the prior written consent of the other party. This Agreement shall be binding upon the parties and their successors and assigns."
        clause_type, confidence = self.classifier.classify_clause(text)
        assert clause_type == "assignment"
        assert confidence > 0.1

    def test_classify_general_text(self):
        text = "The quick brown fox jumped over the lazy dog."
        clause_type, confidence = self.classifier.classify_clause(text)
        assert clause_type == "general"

    def test_classify_empty_text(self):
        clause_type, confidence = self.classifier.classify_clause("")
        assert clause_type == "general"
        assert confidence == 0.0

    def test_classify_all_sections(self):
        sections = [
            {"text": "Either party may terminate upon notice.", "section_number": "1"},
            {"text": "Liability shall not exceed fees paid.", "section_number": "2"},
            {"text": "Information shall remain confidential.", "section_number": "3"},
        ]
        classified = self.classifier.classify_all_sections(sections)
        assert len(classified) == 3
        for section in classified:
            assert "clause_type" in section
            assert "classification_confidence" in section

    def test_get_clause_types(self):
        types = self.classifier.get_clause_types()
        assert "termination" in types
        assert "liability" in types
        assert "confidentiality" in types
        assert "general" in types
        assert len(types) >= 12

    def test_get_clause_description(self):
        desc = self.classifier.get_clause_description("termination")
        assert isinstance(desc, str)
        assert len(desc) > 10

    def test_confidence_scores_bounded(self):
        texts = [
            "This is about termination and cancellation of the agreement immediately.",
            "Payment of $10,000 per month with late fees and penalties.",
        ]
        for text in texts:
            _, confidence = self.classifier.classify_clause(text)
            assert 0.0 <= confidence <= 1.0
