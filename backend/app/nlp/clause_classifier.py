import re
from typing import Dict, List, Optional, Tuple


class ClauseClassifier:
    """Classifies contract sections into clause types using keyword/pattern matching."""

    CLAUSE_PATTERNS: Dict[str, Dict] = {
        "termination": {
            "keywords": [
                "terminat", "cancel", "expir", "end of term", "cease",
                "wind down", "early termination", "termination for cause",
                "termination for convenience", "right to terminate",
            ],
            "patterns": [
                r"(?:either|any)\s+party\s+may\s+terminat",
                r"terminat\w+\s+(?:of|for)\s+(?:cause|convenience|breach)",
                r"(?:upon|after)\s+(?:expiration|termination)",
                r"(?:right|option)\s+to\s+terminat",
                r"(?:30|60|90|180)\s*(?:-?\s*day)\s+(?:notice|written\s+notice)\s+(?:of\s+)?terminat",
            ],
            "weight": 1.0,
        },
        "liability": {
            "keywords": [
                "liability", "liable", "limitation of liability",
                "cap on liability", "aggregate liability", "direct damages",
                "consequential damages", "incidental damages", "special damages",
                "limitation on damages",
            ],
            "patterns": [
                r"(?:limit|cap)\w*\s+(?:on\s+|of\s+)?(?:total\s+)?(?:aggregate\s+)?liabilit",
                r"(?:in\s+no\s+event|under\s+no\s+circumstance)\s+(?:shall|will)",
                r"(?:shall|will)\s+not\s+(?:be\s+)?(?:liable|responsible)\s+for",
                r"(?:total|aggregate|cumulative)\s+liabilit",
                r"(?:direct|indirect|consequential|incidental|special|punitive)\s+damages?",
            ],
            "weight": 1.2,
        },
        "indemnification": {
            "keywords": [
                "indemnif", "hold harmless", "defend and indemnify",
                "indemnity", "indemnification obligation", "third party claim",
                "losses and damages",
            ],
            "patterns": [
                r"(?:shall|agrees?\s+to)\s+(?:indemnif|defend\s+and\s+hold\s+harmless)",
                r"hold\s+harmless\s+(?:and\s+indemnif)?",
                r"indemnif\w+\s+(?:against|from|for)\s+(?:any|all)",
                r"third[- ]party\s+claim",
            ],
            "weight": 1.1,
        },
        "confidentiality": {
            "keywords": [
                "confidential", "non-disclosure", "nda", "proprietary",
                "trade secret", "confidential information", "receiving party",
                "disclosing party", "confidentiality obligation",
            ],
            "patterns": [
                r"confidential\s+information\s+(?:means|includes|shall)",
                r"(?:shall|must|agrees?\s+to)\s+(?:keep|maintain|treat)\s+(?:as\s+)?confidential",
                r"(?:not|shall\s+not)\s+(?:disclose|reveal|divulge)",
                r"non[- ]?disclosure",
                r"proprietary\s+(?:information|data|material)",
            ],
            "weight": 1.0,
        },
        "intellectual_property": {
            "keywords": [
                "intellectual property", "patent", "trademark", "copyright",
                "trade secret", "license grant", "ip rights", "work product",
                "ownership of", "proprietary rights", "invention",
            ],
            "patterns": [
                r"intellectual\s+property\s+(?:rights?|ownership)",
                r"(?:all|any)\s+(?:patent|trademark|copyright|trade\s+secret)",
                r"(?:grant|license|assign)\w*\s+(?:of\s+)?(?:rights?|license|interest)",
                r"(?:work|work\s+product|invention|creation)\s+(?:made|created|developed)",
                r"(?:own|ownership\s+of)\s+(?:all|any)\s+(?:ip|intellectual\s+property)",
            ],
            "weight": 1.0,
        },
        "payment": {
            "keywords": [
                "payment", "fee", "compensation", "invoice", "billing",
                "price", "cost", "charge", "remuneration", "consideration",
                "net 30", "net 60", "payment terms",
            ],
            "patterns": [
                r"(?:payment|fee|compensation|price)\s+(?:shall\s+be|of|terms)",
                r"(?:invoice|bill)\w*\s+(?:within|by|no\s+later\s+than)",
                r"(?:net\s+)?\d+\s+(?:days?|business\s+days?)\s+(?:from|after|of)",
                r"\$[\d,]+(?:\.\d{2})?\s+(?:per|each|monthly|annually|yearly)",
                r"(?:annual|monthly|quarterly|weekly)\s+(?:fee|payment|rate|salary)",
            ],
            "weight": 0.9,
        },
        "warranty": {
            "keywords": [
                "warrant", "representation", "guarantee", "as is",
                "disclaimer of warrant", "express warrant",
                "implied warrant", "merchantability", "fitness for",
            ],
            "patterns": [
                r"(?:represents?\s+and\s+)?warrants?\s+that",
                r"(?:as[\s-]is|without\s+warrant|no\s+warrant)",
                r"(?:disclaimer|disclaim)\s+(?:of\s+)?(?:all\s+)?warrant",
                r"(?:implied|express)\s+warrant\w*\s+(?:of|including)",
                r"merchantability|fitness\s+for\s+a\s+particular\s+purpose",
            ],
            "weight": 1.0,
        },
        "non_compete": {
            "keywords": [
                "non-compete", "noncompete", "non-competition",
                "restrictive covenant", "covenant not to compete",
                "compete with", "competitive activity",
            ],
            "patterns": [
                r"(?:shall|will|agrees?\s+to)\s+not\s+(?:directly\s+or\s+indirectly\s+)?compet",
                r"non[- ]?compet\w+\s+(?:agreement|covenant|clause|provision|restriction)",
                r"(?:during|for\s+a\s+period\s+of)\s+\d+\s+(?:year|month)s?\s+(?:after|following)",
                r"restrictive\s+covenant",
            ],
            "weight": 1.1,
        },
        "force_majeure": {
            "keywords": [
                "force majeure", "act of god", "beyond control",
                "unforeseeable", "extraordinary event", "pandemic",
                "natural disaster", "war", "government action",
            ],
            "patterns": [
                r"force\s+majeure",
                r"act\s+of\s+god",
                r"(?:beyond|outside)\s+(?:the\s+)?(?:reasonable\s+)?control",
                r"(?:war|flood|earthquake|pandemic|epidemic|strike|lockout|riot|embargo)",
                r"(?:shall|will)\s+(?:not\s+be|be)\s+(?:liable|excused|relieved)\s+(?:for|from|of)",
            ],
            "weight": 0.8,
        },
        "dispute_resolution": {
            "keywords": [
                "dispute", "arbitrat", "mediat", "litigation",
                "governing law", "jurisdiction", "venue",
                "forum selection", "choice of law",
            ],
            "patterns": [
                r"(?:any|all)\s+(?:disputes?|controversies?|claims?)\s+(?:arising|relating|connected)",
                r"(?:shall\s+be\s+)?(?:resolved|settled|determined)\s+(?:by|through)\s+(?:binding\s+)?(?:arbitrat|mediat|litigation)",
                r"(?:governing|applicable)\s+law",
                r"(?:exclusive|non-exclusive)\s+(?:jurisdiction|venue)",
            ],
            "weight": 0.9,
        },
        "assignment": {
            "keywords": [
                "assign", "transfer", "delegate", "successor",
                "binding upon", "change of control",
            ],
            "patterns": [
                r"(?:shall|may)\s+(?:not\s+)?(?:assign|transfer|delegate)",
                r"(?:binding\s+upon|inure\s+to\s+the\s+benefit\s+of)\s+(?:the\s+)?(?:parties?|successors?|assigns?)",
                r"(?:without|with)\s+(?:the\s+)?(?:prior\s+)?(?:written\s+)?consent",
                r"change\s+of\s+control",
            ],
            "weight": 0.8,
        },
        "insurance": {
            "keywords": [
                "insurance", "policy", "coverage", "insure",
                "general liability", "professional liability",
                "workers compensation", "certificate of insurance",
            ],
            "patterns": [
                r"(?:shall|must|agrees?\s+to)\s+(?:maintain|obtain|procure)\s+(?:adequate\s+)?insurance",
                r"(?:general|professional|commercial)\s+(?:liability\s+)?insurance",
                r"(?:minimum|not\s+less\s+than)\s+\$[\d,]+\s+(?:per\s+(?:occurrence|claim|year))",
                r"certificate\s+of\s+insurance",
            ],
            "weight": 0.7,
        },
    }

    def classify_clause(self, text: str) -> Tuple[str, float]:
        if not text or len(text.strip()) < 10:
            return ("general", 0.0)

        text_lower = text.lower()
        scores: Dict[str, float] = {}

        for clause_type, config in self.CLAUSE_PATTERNS.items():
            score = 0.0

            keyword_matches = sum(
                1 for kw in config["keywords"] if kw.lower() in text_lower
            )
            if keyword_matches > 0:
                score += min(keyword_matches * 0.15, 0.6)

            pattern_matches = 0
            for pattern in config["patterns"]:
                if re.search(pattern, text_lower):
                    pattern_matches += 1
            if pattern_matches > 0:
                score += min(pattern_matches * 0.2, 0.5)

            score *= config["weight"]
            scores[clause_type] = min(score, 1.0)

        if not scores or max(scores.values()) < 0.1:
            return ("general", 0.0)

        best_type = max(scores, key=scores.get)
        return (best_type, scores[best_type])

    def classify_all_sections(self, sections: List[Dict]) -> List[Dict]:
        classified = []
        for section in sections:
            text = section.get("text", "")
            clause_type, confidence = self.classify_clause(text)
            classified.append({
                **section,
                "clause_type": clause_type,
                "classification_confidence": confidence,
            })
        return classified

    def get_clause_types(self) -> List[str]:
        return list(self.CLAUSE_PATTERNS.keys()) + ["general"]

    def get_clause_description(self, clause_type: str) -> str:
        descriptions = {
            "termination": "Provisions governing contract termination, expiration, and related procedures",
            "liability": "Limitations on liability, damage caps, and exclusions",
            "indemnification": "Indemnification obligations and hold-harmless provisions",
            "confidentiality": "Confidentiality obligations, NDA terms, and information protection",
            "intellectual_property": "IP ownership, licensing, and rights assignment",
            "payment": "Payment terms, fees, invoicing, and financial obligations",
            "warranty": "Warranties, representations, and disclaimers",
            "non_compete": "Non-competition and restrictive covenant provisions",
            "force_majeure": "Force majeure events and excusal from performance",
            "dispute_resolution": "Dispute resolution mechanisms, governing law, and jurisdiction",
            "assignment": "Assignment restrictions and change of control provisions",
            "insurance": "Insurance requirements and coverage provisions",
            "general": "General or unclassified contract provisions",
        }
        return descriptions.get(clause_type, "Contract provision")
