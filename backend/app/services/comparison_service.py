import difflib
import re
from typing import Dict, List, Optional, Tuple

from app.nlp.clause_similarity import ClauseSimilarity
from app.nlp.preprocessor import TextPreprocessor


class ComparisonService:
    """Compares two contract versions at word-level and clause-level."""

    def __init__(self):
        self.similarity = ClauseSimilarity()
        self.preprocessor = TextPreprocessor()

    def compare_contracts(
        self,
        text_a: str,
        text_b: str,
        clauses_a: List[Dict],
        clauses_b: List[Dict],
    ) -> Dict:
        word_diffs = self.compute_word_diffs(text_a, text_b)

        clause_diffs = self.compute_clause_diffs(clauses_a, clauses_b)

        overall_similarity = self._compute_overall_similarity(text_a, text_b)

        stats = self._compute_diff_stats(word_diffs, clause_diffs)

        impact_summary = self._compute_impact_summary(clause_diffs)

        risk_delta = self._compute_risk_delta(clauses_a, clauses_b, clause_diffs)

        return {
            "overall_similarity": overall_similarity,
            "total_changes": stats["total"],
            "additions": stats["additions"],
            "deletions": stats["deletions"],
            "modifications": stats["modifications"],
            "word_level_diffs": word_diffs,
            "clause_diffs": clause_diffs,
            "impact_summary": impact_summary,
            "risk_delta": risk_delta,
        }

    def compute_word_diffs(self, text_a: str, text_b: str) -> List[Dict]:
        words_a = text_a.split()
        words_b = text_b.split()

        matcher = difflib.SequenceMatcher(None, words_a, words_b)
        diffs = []

        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "equal":
                diffs.append({
                    "type": "unchanged",
                    "old_text": " ".join(words_a[i1:i2]),
                    "new_text": " ".join(words_b[j1:j2]),
                    "old_start": i1,
                    "old_end": i2,
                    "new_start": j1,
                    "new_end": j2,
                })
            elif tag == "replace":
                diffs.append({
                    "type": "modified",
                    "old_text": " ".join(words_a[i1:i2]),
                    "new_text": " ".join(words_b[j1:j2]),
                    "old_start": i1,
                    "old_end": i2,
                    "new_start": j1,
                    "new_end": j2,
                })
            elif tag == "delete":
                diffs.append({
                    "type": "removed",
                    "old_text": " ".join(words_a[i1:i2]),
                    "new_text": None,
                    "old_start": i1,
                    "old_end": i2,
                    "new_start": j1,
                    "new_end": j1,
                })
            elif tag == "insert":
                diffs.append({
                    "type": "added",
                    "old_text": None,
                    "new_text": " ".join(words_b[j1:j2]),
                    "old_start": i1,
                    "old_end": i1,
                    "new_start": j1,
                    "new_end": j2,
                })

        return diffs

    def compute_clause_diffs(
        self, clauses_a: List[Dict], clauses_b: List[Dict]
    ) -> List[Dict]:
        matches = self.similarity.find_matching_clauses(
            clauses_a, clauses_b, threshold=0.4
        )

        clause_diffs = []

        for match in matches:
            source = match.get("source_clause")
            target = match.get("target_clause")
            sim_score = match.get("similarity_score", 0)

            if source and target:
                if sim_score >= 0.95:
                    status = "unchanged"
                else:
                    status = "modified"

                word_diffs = []
                if status == "modified":
                    word_diffs = self.compute_word_diffs(
                        source.get("text", ""), target.get("text", "")
                    )
                    word_diffs = [d for d in word_diffs if d["type"] != "unchanged"]

                impact = self._assess_change_impact(
                    source, target, sim_score, word_diffs
                )

                clause_diffs.append({
                    "clause_type": source.get("clause_type", target.get("clause_type", "general")),
                    "old_clause": {
                        "text": source.get("text", ""),
                        "clause_type": source.get("clause_type"),
                        "risk_score": source.get("risk_score"),
                        "risk_level": source.get("risk_level"),
                        "section_number": source.get("section_number"),
                    },
                    "new_clause": {
                        "text": target.get("text", ""),
                        "clause_type": target.get("clause_type"),
                        "risk_score": target.get("risk_score"),
                        "risk_level": target.get("risk_level"),
                        "section_number": target.get("section_number"),
                    },
                    "status": status,
                    "similarity_score": sim_score,
                    "word_diffs": word_diffs,
                    "impact_score": impact["score"],
                    "impact_level": impact["level"],
                })

            elif source and not target:
                clause_diffs.append({
                    "clause_type": source.get("clause_type", "general"),
                    "old_clause": {
                        "text": source.get("text", ""),
                        "clause_type": source.get("clause_type"),
                        "risk_score": source.get("risk_score"),
                        "risk_level": source.get("risk_level"),
                    },
                    "new_clause": None,
                    "status": "removed",
                    "similarity_score": 0.0,
                    "word_diffs": [],
                    "impact_score": 7.0,
                    "impact_level": "high",
                })

            elif not source and target:
                clause_diffs.append({
                    "clause_type": target.get("clause_type", "general"),
                    "old_clause": None,
                    "new_clause": {
                        "text": target.get("text", ""),
                        "clause_type": target.get("clause_type"),
                        "risk_score": target.get("risk_score"),
                        "risk_level": target.get("risk_level"),
                    },
                    "status": "added",
                    "similarity_score": 0.0,
                    "word_diffs": [],
                    "impact_score": 5.0,
                    "impact_level": "medium",
                })

        return clause_diffs

    def _compute_overall_similarity(self, text_a: str, text_b: str) -> float:
        norm_a = self.preprocessor.normalize_for_comparison(text_a)
        norm_b = self.preprocessor.normalize_for_comparison(text_b)
        ratio = difflib.SequenceMatcher(None, norm_a.split(), norm_b.split()).ratio()
        return round(ratio, 4)

    def _compute_diff_stats(
        self, word_diffs: List[Dict], clause_diffs: List[Dict]
    ) -> Dict:
        additions = sum(1 for d in word_diffs if d["type"] == "added")
        deletions = sum(1 for d in word_diffs if d["type"] == "removed")
        modifications = sum(1 for d in word_diffs if d["type"] == "modified")

        return {
            "total": additions + deletions + modifications,
            "additions": additions,
            "deletions": deletions,
            "modifications": modifications,
        }

    def _assess_change_impact(
        self,
        old_clause: Dict,
        new_clause: Dict,
        similarity: float,
        word_diffs: List[Dict],
    ) -> Dict:
        base_score = (1.0 - similarity) * 10

        high_impact_types = {"liability", "indemnification", "termination", "non_compete"}
        clause_type = old_clause.get("clause_type", "general")
        if clause_type in high_impact_types:
            base_score *= 1.3

        old_risk = old_clause.get("risk_score", 0) or 0
        new_risk = new_clause.get("risk_score", 0) or 0
        risk_change = new_risk - old_risk
        if risk_change > 2:
            base_score *= 1.2

        score = min(round(base_score, 2), 10.0)

        if score >= 7:
            level = "critical"
        elif score >= 5:
            level = "high"
        elif score >= 3:
            level = "medium"
        else:
            level = "low"

        return {"score": score, "level": level}

    def _compute_impact_summary(self, clause_diffs: List[Dict]) -> Dict:
        impacts_by_level = {"critical": [], "high": [], "medium": [], "low": []}

        for diff in clause_diffs:
            level = diff.get("impact_level", "low")
            impacts_by_level[level].append({
                "clause_type": diff.get("clause_type"),
                "status": diff.get("status"),
                "impact_score": diff.get("impact_score"),
            })

        return {
            "critical_changes": len(impacts_by_level["critical"]),
            "high_changes": len(impacts_by_level["high"]),
            "medium_changes": len(impacts_by_level["medium"]),
            "low_changes": len(impacts_by_level["low"]),
            "details": impacts_by_level,
        }

    def _compute_risk_delta(
        self, clauses_a: List[Dict], clauses_b: List[Dict], clause_diffs: List[Dict]
    ) -> Dict:
        risk_a = {}
        risk_b = {}
        for c in clauses_a:
            ctype = c.get("clause_type", "general")
            risk_a[ctype] = max(risk_a.get(ctype, 0), c.get("risk_score", 0) or 0)
        for c in clauses_b:
            ctype = c.get("clause_type", "general")
            risk_b[ctype] = max(risk_b.get(ctype, 0), c.get("risk_score", 0) or 0)

        all_types = set(list(risk_a.keys()) + list(risk_b.keys()))
        deltas = {}
        for ctype in all_types:
            old_score = risk_a.get(ctype, 0)
            new_score = risk_b.get(ctype, 0)
            deltas[ctype] = {
                "old_score": old_score,
                "new_score": new_score,
                "delta": round(new_score - old_score, 2),
                "direction": "increased" if new_score > old_score else (
                    "decreased" if new_score < old_score else "unchanged"
                ),
            }

        avg_old = sum(risk_a.values()) / max(len(risk_a), 1)
        avg_new = sum(risk_b.values()) / max(len(risk_b), 1)

        return {
            "overall_old": round(avg_old, 2),
            "overall_new": round(avg_new, 2),
            "overall_delta": round(avg_new - avg_old, 2),
            "by_clause_type": deltas,
        }
