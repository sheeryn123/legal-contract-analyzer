import pytest
from app.nlp.entity_extractor import EntityExtractor
from tests.conftest import SAMPLE_CONTRACT_TEXT


class TestEntityExtractor:

    def setup_method(self):
        self.extractor = EntityExtractor()

    def test_extract_monetary_amounts(self):
        text = "The fee shall be $10,000 per month. Total contract value is $120,000."
        entities = self.extractor.extract_entities(text)
        monetary = [e for e in entities if e["entity_type"] == "MONETARY_AMOUNT"]
        assert len(monetary) >= 1
        amounts_text = [e["text"] for e in monetary]
        assert any("10,000" in t for t in amounts_text)

    def test_extract_dates(self):
        text = "This agreement is effective as of January 1, 2026 and expires on December 31, 2026."
        entities = self.extractor.extract_entities(text)
        dates = [e for e in entities if e["entity_type"] == "DATE"]
        assert len(dates) >= 1

    def test_extract_durations(self):
        text = "The term shall be 12 months with a 30 day notice period."
        entities = self.extractor.extract_entities(text)
        durations = [e for e in entities if e["entity_type"] == "DURATION"]
        assert len(durations) >= 1

    def test_extract_percentages(self):
        text = "Interest rate of 1.5% per month. Revenue share of 20 percent."
        entities = self.extractor.extract_entities(text)
        pcts = [e for e in entities if e["entity_type"] == "PERCENTAGE"]
        assert len(pcts) >= 1

    def test_extract_obligations(self):
        text = "The Contractor shall deliver all work products within the timeline."
        entities = self.extractor.extract_entities(text)
        obligations = [e for e in entities if e["entity_type"] == "OBLIGATION"]
        assert len(obligations) >= 1

    def test_extract_prohibitions(self):
        text = "The Employee shall not disclose any confidential information to third parties."
        entities = self.extractor.extract_entities(text)
        prohibitions = [e for e in entities if e["entity_type"] == "PROHIBITION"]
        assert len(prohibitions) >= 1

    def test_extract_governing_law(self):
        text = "This agreement shall be governed by the laws of the State of Delaware."
        entities = self.extractor.extract_entities(text)
        gov_law = [e for e in entities if e["entity_type"] == "GOVERNING_LAW"]
        assert len(gov_law) >= 1

    def test_extract_from_full_contract(self):
        entities = self.extractor.extract_entities(SAMPLE_CONTRACT_TEXT)
        assert len(entities) > 5
        entity_types = set(e["entity_type"] for e in entities)
        assert len(entity_types) >= 3

    def test_extract_parties(self):
        text = '''This Agreement is between "Acme Corp" (the "Company") and "Beta LLC" (the "Contractor").'''
        parties = self.extractor.extract_parties(text)
        assert len(parties) >= 1

    def test_entity_has_required_fields(self):
        text = "Payment of $50,000 due on March 15, 2026."
        entities = self.extractor.extract_entities(text)
        for entity in entities:
            assert "entity_type" in entity
            assert "text" in entity
            assert "start_char" in entity
            assert "end_char" in entity
            assert entity["start_char"] >= 0

    def test_get_entity_summary(self):
        entities = [
            {"entity_type": "MONETARY_AMOUNT", "text": "$10,000"},
            {"entity_type": "MONETARY_AMOUNT", "text": "$20,000"},
            {"entity_type": "DATE", "text": "January 1, 2026"},
            {"entity_type": "ORGANIZATION", "text": "Acme Corp"},
        ]
        summary = self.extractor.get_entity_summary(entities)
        assert "MONETARY_AMOUNT" in summary
        assert summary["MONETARY_AMOUNT"]["count"] == 2
        assert len(summary["MONETARY_AMOUNT"]["examples"]) == 2

    def test_empty_text(self):
        entities = self.extractor.extract_entities("")
        assert entities == []

    def test_no_duplicate_entities(self):
        text = "The fee is $10,000. Company pays $10,000."
        entities = self.extractor.extract_entities(text)
        spans = [(e["start_char"], e["end_char"], e["entity_type"]) for e in entities]
        assert len(spans) == len(set(spans))
