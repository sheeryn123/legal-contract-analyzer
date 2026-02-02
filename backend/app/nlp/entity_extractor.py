import re
from typing import Dict, List, Optional

import spacy
from spacy.language import Language

from app.config import settings


class EntityExtractor:
    """Extracts legal entities from contract text using spaCy + custom rules."""

    LEGAL_ENTITY_PATTERNS = {
        "MONETARY_AMOUNT": [
            r"\$[\d,]+(?:\.\d{2})?(?:\s*(?:million|billion|thousand|USD|EUR|GBP))?",
            r"(?:USD|EUR|GBP|CAD|AUD)\s*[\d,]+(?:\.\d{2})?",
            r"[\d,]+(?:\.\d{2})?\s*(?:dollars|euros|pounds|USD|EUR|GBP)",
        ],
        "DATE": [
            r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b",
            r"\b\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}\b",
            r"\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b",
        ],
        "DURATION": [
            r"\b\d+\s*(?:year|month|week|day|hour|business day)s?\b",
            r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten|twelve|twenty|thirty)\s+(?:year|month|week|day)s?\b",
        ],
        "PERCENTAGE": [
            r"\b\d+(?:\.\d+)?%\b",
            r"\b\d+(?:\.\d+)?\s*percent\b",
        ],
        "OBLIGATION": [
            r"\b(?:shall|must|will|agrees?\s+to|is\s+required\s+to|is\s+obligated\s+to)\s+[^\.;]{10,80}",
        ],
        "PROHIBITION": [
            r"\b(?:shall\s+not|must\s+not|may\s+not|is\s+prohibited\s+from|will\s+not)\s+[^\.;]{10,80}",
        ],
        "GOVERNING_LAW": [
            r"(?:governed\s+by|construed\s+(?:in\s+accordance\s+with|under))\s+(?:the\s+)?laws?\s+of\s+(?:the\s+)?([^\.;]+)",
        ],
        "JURISDICTION": [
            r"(?:courts?\s+of|jurisdiction\s+of|venue\s+(?:shall\s+be|in))\s+([^\.;]+)",
        ],
    }

    _instance: Optional["EntityExtractor"] = None
    _nlp: Optional[Language] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _load_model(self):
        if self._nlp is None:
            try:
                self._nlp = spacy.load(settings.SPACY_MODEL)
            except OSError:
                self._nlp = spacy.load("en_core_web_sm")

    def extract_entities(self, text: str) -> List[Dict]:
        self._load_model()
        entities = []
        seen_spans = set()

        doc = self._nlp(text[:100000] if len(text) > 100000 else text)

        for ent in doc.ents:
            mapped_type = self._map_spacy_label(ent.label_)
            if mapped_type:
                span_key = (ent.start_char, ent.end_char, mapped_type)
                if span_key not in seen_spans:
                    seen_spans.add(span_key)
                    entities.append({
                        "entity_type": mapped_type,
                        "text": ent.text.strip(),
                        "start_char": ent.start_char,
                        "end_char": ent.end_char,
                        "confidence": 0.85,
                        "source": "spacy_ner",
                    })

        for entity_type, patterns in self.LEGAL_ENTITY_PATTERNS.items():
            for pattern in patterns:
                for match in re.finditer(pattern, text, re.IGNORECASE):
                    span_key = (match.start(), match.end(), entity_type)
                    overlaps = any(
                        abs(match.start() - s[0]) < 5 and abs(match.end() - s[1]) < 5
                        for s in seen_spans
                    )
                    if not overlaps:
                        seen_spans.add(span_key)
                        entities.append({
                            "entity_type": entity_type,
                            "text": match.group().strip(),
                            "start_char": match.start(),
                            "end_char": match.end(),
                            "confidence": 0.90,
                            "source": "regex_pattern",
                        })

        entities.sort(key=lambda e: e["start_char"])
        return entities

    def extract_parties(self, text: str) -> List[Dict]:
        self._load_model()
        parties = []
        first_section = text[:3000]

        party_patterns = [
            r'"([^"]{2,100})"\s*\((?:the\s+)?"?(Company|Employer|Licensor|Landlord|Provider|Vendor|Seller|Disclosing\s+Party|First\s+Party|Party\s+A)"?\)',
            r'"([^"]{2,100})"\s*\((?:the\s+)?"?(Employee|Licensee|Tenant|Client|Contractor|Buyer|Receiving\s+Party|Second\s+Party|Party\s+B)"?\)',
            r"(?:between|by\s+and\s+between)\s+([A-Z][^,\"]{5,100}?)(?:\s*,\s*a\s+[^,]+(?:corporation|company|LLC|Inc\.|Ltd\.))",
        ]

        for pattern in party_patterns:
            for match in re.finditer(pattern, first_section, re.IGNORECASE):
                name = match.group(1).strip()
                role = match.group(2).strip() if match.lastindex >= 2 else "Party"
                if len(name) > 2 and not name.isupper():
                    parties.append({
                        "name": name,
                        "role": role,
                        "start_char": match.start(),
                        "end_char": match.end(),
                    })

        doc = self._nlp(first_section)
        for ent in doc.ents:
            if ent.label_ == "ORG" and len(ent.text) > 2:
                if not any(p["name"].lower() == ent.text.lower() for p in parties):
                    parties.append({
                        "name": ent.text.strip(),
                        "role": "Organization",
                        "start_char": ent.start_char,
                        "end_char": ent.end_char,
                    })

        return parties

    def _map_spacy_label(self, label: str) -> Optional[str]:
        mapping = {
            "PERSON": "PERSON",
            "ORG": "ORGANIZATION",
            "GPE": "LOCATION",
            "LOC": "LOCATION",
            "DATE": "DATE",
            "MONEY": "MONETARY_AMOUNT",
            "PERCENT": "PERCENTAGE",
            "LAW": "LEGAL_REFERENCE",
            "CARDINAL": None,
            "ORDINAL": None,
            "TIME": None,
        }
        return mapping.get(label)

    def get_entity_summary(self, entities: List[Dict]) -> Dict:
        summary = {}
        for entity in entities:
            etype = entity["entity_type"]
            if etype not in summary:
                summary[etype] = {
                    "count": 0,
                    "examples": [],
                }
            summary[etype]["count"] += 1
            if len(summary[etype]["examples"]) < 5:
                text = entity["text"]
                if text not in summary[etype]["examples"]:
                    summary[etype]["examples"].append(text)
        return summary
