from typing import Dict, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.contract import Contract
from app.nlp.preprocessor import TextPreprocessor
from app.nlp.entity_extractor import EntityExtractor
from app.nlp.clause_classifier import ClauseClassifier
from app.nlp.risk_scorer import RiskScorer
from app.nlp.clause_similarity import ClauseSimilarity
from app.nlp.summarizer import ContractSummarizer
from app.services.contract_service import ContractService


class AnalysisService:
    """Orchestrates full contract analysis pipeline."""

    def __init__(self, custom_risk_rules: Optional[List[Dict]] = None):
        self.preprocessor = TextPreprocessor()
        self.entity_extractor = EntityExtractor()
        self.clause_classifier = ClauseClassifier()
        self.risk_scorer = RiskScorer(custom_rules=custom_risk_rules)
        self.similarity = ClauseSimilarity()
        self.summarizer = ContractSummarizer()

    async def analyze_contract(
        self, db: AsyncSession, contract: Contract
    ) -> Dict:
        raw_text = contract.raw_text or ""
        if not raw_text and contract.file_path:
            raw_text = ContractService.extract_text_from_file(
                contract.file_path, contract.file_type
            )
            contract.raw_text = raw_text
            await db.flush()

        cleaned_text = self.preprocessor.clean_text(raw_text)
        header_info = self.preprocessor.extract_header_info(cleaned_text)

        entities = self.entity_extractor.extract_entities(cleaned_text)
        parties = self.entity_extractor.extract_parties(cleaned_text)
        entity_summary = self.entity_extractor.get_entity_summary(entities)

        sections = self.preprocessor.split_into_sections(cleaned_text)
        classified_sections = self.clause_classifier.classify_all_sections(sections)

        for section in classified_sections:
            section_entities = [
                e for e in entities
                if e.get("start_char", 0) >= section.get("start_char", 0)
                and e.get("end_char", 0) <= section.get("end_char", float("inf"))
            ]
            section["entities"] = section_entities

            risk_result = self.risk_scorer.score_clause(
                section.get("text", ""),
                section.get("clause_type", "general"),
            )
            section["risk_score"] = risk_result["score"]
            section["risk_level"] = risk_result["level"]
            section["risk_factors"] = risk_result["factors"]

            embedding = self.similarity.encode_text(section.get("text", ""))
            section["embedding"] = embedding

        overall_risk = self.risk_scorer.score_contract(classified_sections)
        recommendations = self.risk_scorer.get_recommendations(overall_risk)

        summary = self.summarizer.summarize_contract(
            cleaned_text, classified_sections, entities, overall_risk
        )
        executive_summary = self.summarizer.generate_executive_summary(
            contract.title, classified_sections, overall_risk, entities
        )

        saved_clauses = await ContractService.save_clauses(
            db, contract.id, classified_sections
        )
        saved_entities = await ContractService.save_entities(
            db, contract.id, entities
        )

        metadata = {
            "header_info": header_info,
            "entity_summary": entity_summary,
            "parties": parties,
            "clause_type_counts": self._count_clause_types(classified_sections),
            "recommendations": recommendations,
        }

        await ContractService.update_contract(
            db,
            contract,
            status="analyzed",
            overall_risk_score=overall_risk["overall_score"],
            risk_level=overall_risk["risk_level"],
            summary=executive_summary,
            metadata_json=metadata,
        )

        return {
            "contract_id": contract.id,
            "status": "analyzed",
            "overall_risk_score": overall_risk["overall_score"],
            "risk_level": overall_risk["risk_level"],
            "summary": executive_summary,
            "detailed_summary": summary,
            "clauses": [
                {
                    "id": c.id,
                    "clause_type": c.clause_type,
                    "title": c.title,
                    "text": c.text,
                    "start_char": c.start_char,
                    "end_char": c.end_char,
                    "section_number": c.section_number,
                    "risk_score": c.risk_score,
                    "risk_level": c.risk_level,
                    "risk_factors": c.risk_factors,
                    "entities": c.entities,
                }
                for c in saved_clauses
            ],
            "entities": [
                {
                    "id": e.id,
                    "entity_type": e.entity_type,
                    "text": e.text,
                    "start_char": e.start_char,
                    "end_char": e.end_char,
                    "confidence": e.confidence,
                }
                for e in saved_entities
            ],
            "risk_details": overall_risk,
            "recommendations": recommendations,
            "metadata": metadata,
        }

    def analyze_text_only(self, text: str) -> Dict:
        """Analyze raw text without database persistence. Useful for previews."""
        cleaned_text = self.preprocessor.clean_text(text)
        entities = self.entity_extractor.extract_entities(cleaned_text)
        sections = self.preprocessor.split_into_sections(cleaned_text)
        classified = self.clause_classifier.classify_all_sections(sections)

        for section in classified:
            risk_result = self.risk_scorer.score_clause(
                section.get("text", ""),
                section.get("clause_type", "general"),
            )
            section["risk_score"] = risk_result["score"]
            section["risk_level"] = risk_result["level"]
            section["risk_factors"] = risk_result["factors"]

        overall_risk = self.risk_scorer.score_contract(classified)

        return {
            "clauses": classified,
            "entities": entities,
            "risk": overall_risk,
        }

    def _count_clause_types(self, clauses: List[Dict]) -> Dict[str, int]:
        counts = {}
        for clause in clauses:
            ctype = clause.get("clause_type", "general")
            counts[ctype] = counts.get(ctype, 0) + 1
        return counts
