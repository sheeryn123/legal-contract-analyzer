import re
from typing import Dict, List, Optional, Tuple


class RiskScorer:
    """Scores contract clauses for risk based on configurable rules and patterns."""

    DEFAULT_RISK_INDICATORS: Dict[str, List[Dict]] = {
        "termination": [
            {
                "name": "Unilateral termination without cause",
                "pattern": r"(?:either|any)\s+party\s+may\s+terminat\w+\s+(?:this|the)\s+(?:agreement|contract)\s+(?:at\s+any\s+time|for\s+(?:any|no)\s+reason|without\s+cause)",
                "severity": "high",
                "weight": 3.0,
                "explanation": "Allows termination without cause, creating uncertainty",
            },
            {
                "name": "Short notice period",
                "pattern": r"(?:upon|with)\s+(\d+)\s*(?:-?\s*day)\s+(?:prior\s+)?(?:written\s+)?notice",
                "severity": "medium",
                "weight": 2.0,
                "explanation": "Short termination notice period may not provide adequate transition time",
                "threshold_check": lambda m: int(m.group(1)) < 30,
            },
            {
                "name": "No cure period for breach",
                "pattern": r"(?:immediate|immediately)\s+(?:terminat|upon\s+breach)",
                "severity": "high",
                "weight": 2.5,
                "explanation": "No opportunity to cure a breach before termination",
            },
            {
                "name": "Automatic renewal",
                "pattern": r"(?:automatic(?:ally)?|auto)[- ]?renew",
                "severity": "medium",
                "weight": 1.5,
                "explanation": "Contract auto-renews which may lead to unintended extensions",
            },
        ],
        "liability": [
            {
                "name": "Unlimited liability",
                "pattern": r"(?:unlimited|no\s+(?:cap|limit|limitation)\s+(?:on|to))\s+(?:total\s+)?liabilit",
                "severity": "critical",
                "weight": 4.0,
                "explanation": "No cap on total liability exposure",
            },
            {
                "name": "Broad consequential damages",
                "pattern": r"(?:including|shall\s+include)\s+(?:but\s+not\s+limited\s+to\s+)?(?:consequential|indirect|special|punitive)\s+damages",
                "severity": "high",
                "weight": 3.0,
                "explanation": "Exposure to consequential/indirect damages",
            },
            {
                "name": "No limitation on liability",
                "pattern": r"(?:shall\s+be|is|are)\s+(?:fully\s+)?(?:liable|responsible)\s+for\s+(?:any\s+and\s+)?all\s+(?:damages?|losses?|costs?|claims?)",
                "severity": "high",
                "weight": 3.0,
                "explanation": "Broad liability for all damages without limitation",
            },
            {
                "name": "Liability exceeds contract value",
                "pattern": r"liabilit\w+\s+(?:shall\s+)?not\s+exceed\s+(?:\d+\s+times|twice|triple)",
                "severity": "medium",
                "weight": 2.0,
                "explanation": "Liability cap exceeds single contract value",
            },
        ],
        "indemnification": [
            {
                "name": "Broad indemnification obligation",
                "pattern": r"indemnif\w+\s+(?:and\s+hold\s+harmless\s+)?(?:against|from(?:\s+and\s+against)?)\s+(?:any\s+and\s+)?all\s+(?:claims?|losses?|damages?|liabilit)",
                "severity": "high",
                "weight": 3.0,
                "explanation": "Very broad indemnification scope covering all claims",
            },
            {
                "name": "One-sided indemnification",
                "pattern": r"(?:you|client|contractor|vendor|provider)\s+(?:shall|agrees?\s+to|will)\s+indemnif",
                "severity": "high",
                "weight": 2.5,
                "explanation": "Indemnification obligation is one-sided",
            },
            {
                "name": "Third-party IP indemnification",
                "pattern": r"indemnif\w+\s+(?:for|against|from)\s+(?:any\s+)?(?:intellectual\s+property|patent|copyright|trademark)\s+(?:infringement|claim)",
                "severity": "medium",
                "weight": 2.0,
                "explanation": "IP infringement indemnification may have broad scope",
            },
        ],
        "confidentiality": [
            {
                "name": "Perpetual confidentiality",
                "pattern": r"(?:perpetual|indefinit|surviv\w+\s+terminat)\w*\s+(?:confidentialit|obligation)",
                "severity": "medium",
                "weight": 2.0,
                "explanation": "Confidentiality obligations have no expiration",
            },
            {
                "name": "Broad definition of confidential information",
                "pattern": r"(?:all|any)\s+(?:information|data|materials?)\s+(?:disclosed|provided|shared|communicated)\s+(?:by|to|between)",
                "severity": "medium",
                "weight": 1.5,
                "explanation": "Overly broad definition of what constitutes confidential information",
            },
            {
                "name": "No exceptions to confidentiality",
                "pattern": r"(?:without\s+exception|no\s+exception|regardless\s+of)",
                "severity": "medium",
                "weight": 1.5,
                "explanation": "No standard exceptions (public domain, independent development, etc.)",
            },
        ],
        "intellectual_property": [
            {
                "name": "Full IP assignment",
                "pattern": r"(?:assign|transfer|convey)\w*\s+(?:all|any\s+and\s+all)\s+(?:right|title|interest)\s+(?:in\s+and\s+to)",
                "severity": "high",
                "weight": 3.0,
                "explanation": "Complete transfer of IP rights with no retained rights",
            },
            {
                "name": "Work-for-hire clause",
                "pattern": r"(?:work(?:\s+|-)?(?:for|made\s+for)[- ]?hire|deemed\s+to\s+be\s+(?:a\s+)?work)",
                "severity": "medium",
                "weight": 2.0,
                "explanation": "Work-for-hire provisions may affect IP ownership",
            },
            {
                "name": "Pre-existing IP risk",
                "pattern": r"(?:pre-existing|prior|background)\s+(?:ip|intellectual\s+property|work|technology)",
                "severity": "low",
                "weight": 1.0,
                "explanation": "Pre-existing IP provisions should be reviewed",
            },
        ],
        "payment": [
            {
                "name": "Late payment penalties",
                "pattern": r"(?:interest|penalty|late\s+fee)\s+(?:of|at)\s+(?:\d+(?:\.\d+)?%|the\s+(?:rate|maximum))",
                "severity": "medium",
                "weight": 1.5,
                "explanation": "Late payment attracts interest or penalties",
            },
            {
                "name": "No payment terms specified",
                "pattern": r"(?:upon\s+receipt|due\s+immediately|payable\s+upon\s+demand)",
                "severity": "medium",
                "weight": 2.0,
                "explanation": "Immediate payment terms with no net period",
            },
            {
                "name": "Price escalation clause",
                "pattern": r"(?:increase|adjust|escalat)\w*\s+(?:the\s+)?(?:price|fee|rate|cost)\s+(?:by|at|up\s+to)",
                "severity": "medium",
                "weight": 1.5,
                "explanation": "Prices may be increased unilaterally",
            },
        ],
        "non_compete": [
            {
                "name": "Broad non-compete scope",
                "pattern": r"(?:worldwide|global|any\s+(?:state|country|jurisdiction|market))",
                "severity": "high",
                "weight": 3.0,
                "explanation": "Non-compete has extremely broad geographic scope",
            },
            {
                "name": "Extended non-compete period",
                "pattern": r"(?:for\s+a\s+period\s+of|during\s+the)\s+(\d+)\s+year",
                "severity": "high",
                "weight": 2.5,
                "explanation": "Non-compete period may be unreasonably long",
                "threshold_check": lambda m: int(m.group(1)) > 2,
            },
            {
                "name": "Non-solicitation",
                "pattern": r"(?:shall|will|agrees?\s+to)\s+not\s+(?:directly\s+or\s+indirectly\s+)?(?:solicit|recruit|hire|engage)",
                "severity": "medium",
                "weight": 2.0,
                "explanation": "Non-solicitation clause restricts hiring/engagement",
            },
        ],
        "warranty": [
            {
                "name": "AS-IS / No warranty",
                "pattern": r"(?:as[\s-]is|without\s+(?:any\s+)?warrant|no\s+warrant)",
                "severity": "high",
                "weight": 2.5,
                "explanation": "No warranties provided, accepting product/service as-is",
            },
            {
                "name": "Disclaimer of implied warranties",
                "pattern": r"disclaim\w*\s+(?:all\s+)?(?:implied\s+)?warrant\w*\s+(?:of\s+)?(?:merchantability|fitness)",
                "severity": "medium",
                "weight": 2.0,
                "explanation": "Key implied warranties are disclaimed",
            },
        ],
    }

    def __init__(self, custom_rules: Optional[List[Dict]] = None):
        self.custom_rules = custom_rules or []

    def score_clause(
        self, text: str, clause_type: str
    ) -> Dict:
        if not text or len(text.strip()) < 10:
            return {
                "score": 0.0,
                "level": "low",
                "factors": [],
            }

        factors = []
        total_weight = 0.0
        max_possible_weight = 0.0

        indicators = self.DEFAULT_RISK_INDICATORS.get(clause_type, [])
        all_rules = indicators + [
            r for r in self.custom_rules
            if r.get("clause_type") in (clause_type, None)
        ]

        text_lower = text.lower()

        for rule in all_rules:
            pattern = rule.get("pattern", "")
            if not pattern:
                keywords = rule.get("keywords", [])
                if keywords and any(kw.lower() in text_lower for kw in keywords):
                    weight = rule.get("risk_weight", rule.get("weight", 1.0))
                    total_weight += weight
                    factors.append({
                        "name": rule.get("name", "Custom rule"),
                        "severity": rule.get("severity", "medium"),
                        "explanation": rule.get("explanation", rule.get("description", "")),
                        "weight": weight,
                    })
                max_possible_weight += rule.get("risk_weight", rule.get("weight", 1.0))
                continue

            match = re.search(pattern, text_lower)
            max_possible_weight += rule.get("weight", 1.0)

            if match:
                threshold_fn = rule.get("threshold_check")
                if threshold_fn and not threshold_fn(match):
                    continue

                weight = rule.get("weight", 1.0)
                total_weight += weight
                matched_text = match.group()
                if len(matched_text) > 200:
                    matched_text = matched_text[:200] + "..."

                factors.append({
                    "name": rule.get("name", "Risk indicator"),
                    "severity": rule.get("severity", "medium"),
                    "explanation": rule.get("explanation", ""),
                    "weight": weight,
                    "matched_text": matched_text,
                })

        score = min(total_weight / max(max_possible_weight, 1.0) * 10, 10.0)
        level = self._score_to_level(score)

        return {
            "score": round(score, 2),
            "level": level,
            "factors": factors,
        }

    def score_contract(
        self, clauses: List[Dict]
    ) -> Dict:
        if not clauses:
            return {
                "overall_score": 0.0,
                "risk_level": "low",
                "clause_scores": [],
                "summary": {
                    "critical": 0,
                    "high": 0,
                    "medium": 0,
                    "low": 0,
                },
            }

        clause_scores = []
        severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        total_score = 0.0
        weighted_total = 0.0
        total_weight = 0.0

        for clause in clauses:
            result = self.score_clause(
                clause.get("text", ""),
                clause.get("clause_type", "general"),
            )
            clause_weight = self._type_weight(clause.get("clause_type", "general"))
            weighted_total += result["score"] * clause_weight
            total_weight += clause_weight
            total_score += result["score"]
            severity_counts[result["level"]] += 1

            clause_scores.append({
                "clause_type": clause.get("clause_type"),
                "title": clause.get("title"),
                "section_number": clause.get("section_number"),
                "risk_score": result["score"],
                "risk_level": result["level"],
                "factors": result["factors"],
            })

        overall_score = round(weighted_total / max(total_weight, 1.0), 2)
        overall_level = self._score_to_level(overall_score)

        if severity_counts["critical"] > 0:
            overall_level = "critical"
            overall_score = max(overall_score, 8.0)
        elif severity_counts["high"] >= 3:
            overall_level = "high"
            overall_score = max(overall_score, 6.0)

        return {
            "overall_score": overall_score,
            "risk_level": overall_level,
            "clause_scores": clause_scores,
            "summary": severity_counts,
        }

    def _score_to_level(self, score: float) -> str:
        if score >= 8.0:
            return "critical"
        elif score >= 5.5:
            return "high"
        elif score >= 3.0:
            return "medium"
        else:
            return "low"

    def _type_weight(self, clause_type: str) -> float:
        weights = {
            "liability": 1.5,
            "indemnification": 1.4,
            "termination": 1.3,
            "intellectual_property": 1.2,
            "non_compete": 1.2,
            "confidentiality": 1.1,
            "warranty": 1.1,
            "payment": 1.0,
            "force_majeure": 0.8,
            "dispute_resolution": 0.9,
            "assignment": 0.8,
            "insurance": 0.7,
            "general": 0.5,
        }
        return weights.get(clause_type, 1.0)

    def get_recommendations(self, risk_result: Dict) -> List[Dict]:
        recommendations = []

        for clause_score in risk_result.get("clause_scores", []):
            if clause_score["risk_level"] in ("high", "critical"):
                for factor in clause_score.get("factors", []):
                    if factor["severity"] in ("high", "critical"):
                        recommendations.append({
                            "clause_type": clause_score["clause_type"],
                            "priority": "high" if factor["severity"] == "critical" else "medium",
                            "issue": factor["name"],
                            "explanation": factor["explanation"],
                            "suggestion": self._get_suggestion(
                                factor["name"], clause_score["clause_type"]
                            ),
                        })

        recommendations.sort(
            key=lambda r: {"high": 0, "medium": 1, "low": 2}.get(r["priority"], 3)
        )
        return recommendations

    def _get_suggestion(self, issue_name: str, clause_type: str) -> str:
        suggestions = {
            "Unlimited liability": "Negotiate a liability cap, typically 1-2x the contract value or 12 months of fees",
            "Broad consequential damages": "Add exclusions for consequential, indirect, and special damages",
            "Full IP assignment": "Consider retaining a license to pre-existing IP and background work",
            "Unilateral termination without cause": "Negotiate mutual termination rights with adequate notice period",
            "No cure period for breach": "Add a cure period (typically 30 days) before termination for breach",
            "Broad indemnification obligation": "Limit indemnification to third-party claims arising from specific causes",
            "One-sided indemnification": "Negotiate mutual indemnification obligations",
            "Broad non-compete scope": "Limit geographic scope to relevant markets and reasonable territory",
            "Extended non-compete period": "Negotiate a shorter non-compete period (12-18 months is typical)",
            "AS-IS / No warranty": "Request basic warranties for functionality and fitness for purpose",
            "Perpetual confidentiality": "Set a reasonable expiration for confidentiality obligations (2-5 years)",
        }
        return suggestions.get(
            issue_name,
            f"Review and negotiate the {clause_type} provisions to reduce risk exposure",
        )
