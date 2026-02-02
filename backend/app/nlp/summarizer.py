import re
from typing import Dict, List, Optional


class ContractSummarizer:
    """Generates contract summaries using extractive summarization and optional LLM."""

    IMPORTANT_CLAUSE_TYPES = [
        "termination", "liability", "indemnification", "payment",
        "confidentiality", "intellectual_property", "warranty",
    ]

    def summarize_contract(
        self,
        text: str,
        clauses: List[Dict],
        entities: List[Dict],
        risk_result: Optional[Dict] = None,
    ) -> str:
        sections = []

        header = self._generate_header_summary(text, entities)
        if header:
            sections.append(header)

        clause_summary = self._summarize_clauses(clauses)
        if clause_summary:
            sections.append(clause_summary)

        if risk_result:
            risk_summary = self._summarize_risks(risk_result)
            if risk_summary:
                sections.append(risk_summary)

        key_terms = self._extract_key_terms(entities)
        if key_terms:
            sections.append(key_terms)

        return "\n\n".join(sections)

    def _generate_header_summary(self, text: str, entities: List[Dict]) -> str:
        lines = []
        lines.append("CONTRACT SUMMARY")
        lines.append("=" * 40)

        parties = [e for e in entities if e.get("entity_type") in ("ORGANIZATION", "PERSON")]
        if parties:
            party_names = list(set(e["text"] for e in parties[:4]))
            lines.append(f"Parties: {', '.join(party_names)}")

        dates = [e for e in entities if e.get("entity_type") == "DATE"]
        if dates:
            lines.append(f"Key Dates: {dates[0]['text']}")

        amounts = [e for e in entities if e.get("entity_type") == "MONETARY_AMOUNT"]
        if amounts:
            amount_texts = list(set(e["text"] for e in amounts[:3]))
            lines.append(f"Financial Terms: {', '.join(amount_texts)}")

        durations = [e for e in entities if e.get("entity_type") == "DURATION"]
        if durations:
            duration_texts = list(set(e["text"] for e in durations[:3]))
            lines.append(f"Duration: {', '.join(duration_texts)}")

        gov_law = [e for e in entities if e.get("entity_type") == "GOVERNING_LAW"]
        if gov_law:
            lines.append(f"Governing Law: {gov_law[0]['text']}")

        return "\n".join(lines)

    def _summarize_clauses(self, clauses: List[Dict]) -> str:
        lines = []
        lines.append("KEY PROVISIONS")
        lines.append("-" * 40)

        type_groups: Dict[str, List[Dict]] = {}
        for clause in clauses:
            ctype = clause.get("clause_type", "general")
            if ctype not in type_groups:
                type_groups[ctype] = []
            type_groups[ctype].append(clause)

        for clause_type in self.IMPORTANT_CLAUSE_TYPES:
            if clause_type in type_groups:
                group = type_groups[clause_type]
                label = clause_type.replace("_", " ").title()
                lines.append(f"\n{label} ({len(group)} provision(s)):")
                for clause in group[:2]:
                    preview = self._get_clause_preview(clause.get("text", ""))
                    risk = clause.get("risk_level", "N/A")
                    lines.append(f"  - {preview} [Risk: {risk}]")

        other_types = [t for t in type_groups if t not in self.IMPORTANT_CLAUSE_TYPES and t != "general"]
        if other_types:
            lines.append(f"\nOther provisions: {', '.join(t.replace('_', ' ').title() for t in other_types)}")

        return "\n".join(lines)

    def _summarize_risks(self, risk_result: Dict) -> str:
        lines = []
        lines.append("RISK ASSESSMENT")
        lines.append("-" * 40)

        overall_score = risk_result.get("overall_score", 0)
        risk_level = risk_result.get("risk_level", "low")
        lines.append(f"Overall Risk Score: {overall_score}/10 ({risk_level.upper()})")

        summary = risk_result.get("summary", {})
        if summary:
            lines.append(
                f"Issues: {summary.get('critical', 0)} critical, "
                f"{summary.get('high', 0)} high, "
                f"{summary.get('medium', 0)} medium, "
                f"{summary.get('low', 0)} low"
            )

        high_risk_clauses = [
            cs for cs in risk_result.get("clause_scores", [])
            if cs.get("risk_level") in ("high", "critical")
        ]
        if high_risk_clauses:
            lines.append("\nHigh-Risk Areas:")
            for cs in high_risk_clauses[:5]:
                ctype = cs.get("clause_type", "").replace("_", " ").title()
                score = cs.get("risk_score", 0)
                lines.append(f"  - {ctype}: Score {score}/10")
                for factor in cs.get("factors", [])[:2]:
                    lines.append(f"    * {factor.get('name', '')}: {factor.get('explanation', '')}")

        return "\n".join(lines)

    def _extract_key_terms(self, entities: List[Dict]) -> str:
        lines = []
        lines.append("KEY TERMS AND ENTITIES")
        lines.append("-" * 40)

        type_groups: Dict[str, List[str]] = {}
        for entity in entities:
            etype = entity.get("entity_type", "OTHER")
            text = entity.get("text", "")
            if etype not in type_groups:
                type_groups[etype] = []
            if text and text not in type_groups[etype]:
                type_groups[etype].append(text)

        display_order = [
            "ORGANIZATION", "PERSON", "MONETARY_AMOUNT", "DATE",
            "DURATION", "PERCENTAGE", "OBLIGATION", "PROHIBITION",
            "GOVERNING_LAW", "JURISDICTION",
        ]

        for etype in display_order:
            if etype in type_groups:
                examples = type_groups[etype][:5]
                label = etype.replace("_", " ").title()
                lines.append(f"\n{label}:")
                for ex in examples:
                    truncated = ex if len(ex) <= 100 else ex[:100] + "..."
                    lines.append(f"  - {truncated}")

        return "\n".join(lines)

    def _get_clause_preview(self, text: str, max_len: int = 150) -> str:
        text = re.sub(r"\s+", " ", text).strip()
        if len(text) <= max_len:
            return text
        truncated = text[:max_len]
        last_space = truncated.rfind(" ")
        if last_space > max_len * 0.7:
            truncated = truncated[:last_space]
        return truncated + "..."

    def generate_executive_summary(
        self,
        contract_title: str,
        clauses: List[Dict],
        risk_result: Dict,
        entities: List[Dict],
    ) -> str:
        parties = [e for e in entities if e.get("entity_type") in ("ORGANIZATION", "PERSON")]
        party_names = list(set(e["text"] for e in parties[:2]))
        party_str = " and ".join(party_names) if party_names else "the parties"

        overall_risk = risk_result.get("risk_level", "low")
        overall_score = risk_result.get("overall_score", 0)
        summary_counts = risk_result.get("summary", {})

        high_risk_areas = [
            cs["clause_type"].replace("_", " ")
            for cs in risk_result.get("clause_scores", [])
            if cs.get("risk_level") in ("high", "critical")
        ]

        executive = []
        executive.append(
            f"This {contract_title or 'agreement'} between {party_str} "
            f"has been analyzed and assigned an overall risk rating of "
            f"{overall_risk.upper()} ({overall_score}/10)."
        )

        total_issues = sum(summary_counts.values())
        if total_issues > 0:
            executive.append(
                f"The analysis identified {total_issues} risk factor(s), "
                f"including {summary_counts.get('critical', 0)} critical "
                f"and {summary_counts.get('high', 0)} high-severity issues."
            )

        if high_risk_areas:
            executive.append(
                f"Key areas requiring attention: {', '.join(high_risk_areas[:5])}."
            )

        executive.append(
            f"The contract contains {len(clauses)} analyzed provision(s) "
            f"across {len(set(c.get('clause_type') for c in clauses))} categories."
        )

        return " ".join(executive)
