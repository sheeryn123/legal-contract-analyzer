import os
import math
from typing import List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import settings
from app.models.contract import Contract, ContractVersion
from app.models.clause import Clause, Entity
from app.models.user import User


class ContractService:

    @staticmethod
    async def create_contract(
        db: AsyncSession,
        title: str,
        filename: str,
        file_path: str,
        file_type: str,
        file_size: int,
        uploaded_by: int,
        team_id: Optional[int] = None,
        parent_id: Optional[int] = None,
        raw_text: Optional[str] = None,
    ) -> Contract:
        version = 1
        if parent_id:
            result = await db.execute(
                select(func.max(Contract.version))
                .where(Contract.parent_id == parent_id)
            )
            max_version = result.scalar()
            version = (max_version or 1) + 1

        contract = Contract(
            title=title,
            filename=filename,
            file_path=file_path,
            file_type=file_type,
            file_size=file_size,
            uploaded_by=uploaded_by,
            team_id=team_id,
            parent_id=parent_id,
            version=version,
            status="uploaded",
            raw_text=raw_text,
        )
        db.add(contract)
        await db.flush()
        return contract

    @staticmethod
    async def get_contract(
        db: AsyncSession, contract_id: int, user: User
    ) -> Optional[Contract]:
        query = (
            select(Contract)
            .options(selectinload(Contract.clauses), selectinload(Contract.entities))
            .where(Contract.id == contract_id)
        )
        if not user.is_superuser:
            query = query.where(
                (Contract.uploaded_by == user.id) | (Contract.team_id == user.team_id)
            )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def list_contracts(
        db: AsyncSession,
        user: User,
        page: int = 1,
        page_size: int = 20,
        status: Optional[str] = None,
        search: Optional[str] = None,
    ) -> Tuple[List[Contract], int]:
        query = select(Contract)
        count_query = select(func.count(Contract.id))

        if not user.is_superuser:
            access_filter = (Contract.uploaded_by == user.id) | (
                Contract.team_id == user.team_id
            )
            query = query.where(access_filter)
            count_query = count_query.where(access_filter)

        if status:
            query = query.where(Contract.status == status)
            count_query = count_query.where(Contract.status == status)

        if search:
            search_filter = Contract.title.ilike(f"%{search}%")
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)

        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        query = (
            query.order_by(Contract.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        result = await db.execute(query)
        contracts = list(result.scalars().all())

        return contracts, total

    @staticmethod
    async def update_contract(
        db: AsyncSession,
        contract: Contract,
        title: Optional[str] = None,
        status: Optional[str] = None,
        overall_risk_score: Optional[float] = None,
        risk_level: Optional[str] = None,
        summary: Optional[str] = None,
        raw_text: Optional[str] = None,
        metadata_json: Optional[dict] = None,
    ) -> Contract:
        if title is not None:
            contract.title = title
        if status is not None:
            contract.status = status
        if overall_risk_score is not None:
            contract.overall_risk_score = overall_risk_score
        if risk_level is not None:
            contract.risk_level = risk_level
        if summary is not None:
            contract.summary = summary
        if raw_text is not None:
            contract.raw_text = raw_text
        if metadata_json is not None:
            contract.metadata_json = metadata_json
        await db.flush()
        return contract

    @staticmethod
    async def delete_contract(
        db: AsyncSession, contract: Contract
    ) -> bool:
        if contract.file_path and os.path.exists(contract.file_path):
            try:
                os.remove(contract.file_path)
            except OSError:
                pass
        await db.delete(contract)
        await db.flush()
        return True

    @staticmethod
    async def save_clauses(
        db: AsyncSession, contract_id: int, clauses_data: List[dict]
    ) -> List[Clause]:
        clauses = []
        for data in clauses_data:
            clause = Clause(
                contract_id=contract_id,
                clause_type=data.get("clause_type", "general"),
                title=data.get("title"),
                text=data.get("text", ""),
                start_char=data.get("start_char"),
                end_char=data.get("end_char"),
                section_number=data.get("section_number"),
                risk_score=data.get("risk_score"),
                risk_level=data.get("risk_level"),
                risk_factors=data.get("risk_factors"),
                entities=data.get("entities"),
                embedding=data.get("embedding"),
            )
            db.add(clause)
            clauses.append(clause)
        await db.flush()
        return clauses

    @staticmethod
    async def save_entities(
        db: AsyncSession, contract_id: int, entities_data: List[dict]
    ) -> List[Entity]:
        entities = []
        for data in entities_data:
            entity = Entity(
                contract_id=contract_id,
                entity_type=data.get("entity_type", "OTHER"),
                text=data.get("text", ""),
                start_char=data.get("start_char"),
                end_char=data.get("end_char"),
                confidence=data.get("confidence"),
                metadata_json=data.get("metadata_json"),
            )
            db.add(entity)
            entities.append(entity)
        await db.flush()
        return entities

    @staticmethod
    async def get_contract_versions(
        db: AsyncSession, contract_id: int
    ) -> List[Contract]:
        result = await db.execute(
            select(Contract)
            .where(
                (Contract.id == contract_id) | (Contract.parent_id == contract_id)
            )
            .order_by(Contract.version.asc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_contract_clauses(
        db: AsyncSession, contract_id: int
    ) -> List[Clause]:
        result = await db.execute(
            select(Clause)
            .where(Clause.contract_id == contract_id)
            .order_by(Clause.start_char.asc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_dashboard_stats(
        db: AsyncSession, user: User
    ) -> dict:
        access_filter = (Contract.uploaded_by == user.id) | (
            Contract.team_id == user.team_id
        )

        total_result = await db.execute(
            select(func.count(Contract.id)).where(access_filter)
        )
        total = total_result.scalar() or 0

        analyzed_result = await db.execute(
            select(func.count(Contract.id))
            .where(access_filter)
            .where(Contract.status == "analyzed")
        )
        analyzed = analyzed_result.scalar() or 0

        avg_risk_result = await db.execute(
            select(func.avg(Contract.overall_risk_score))
            .where(access_filter)
            .where(Contract.overall_risk_score.isnot(None))
        )
        avg_risk = avg_risk_result.scalar()

        risk_distribution_result = await db.execute(
            select(Contract.risk_level, func.count(Contract.id))
            .where(access_filter)
            .where(Contract.risk_level.isnot(None))
            .group_by(Contract.risk_level)
        )
        risk_distribution = {
            row[0]: row[1] for row in risk_distribution_result.all()
        }

        recent_result = await db.execute(
            select(Contract)
            .where(access_filter)
            .order_by(Contract.created_at.desc())
            .limit(5)
        )
        recent = list(recent_result.scalars().all())

        return {
            "total_contracts": total,
            "analyzed_contracts": analyzed,
            "pending_contracts": total - analyzed,
            "average_risk_score": round(avg_risk, 2) if avg_risk else 0.0,
            "risk_distribution": risk_distribution,
            "recent_contracts": recent,
        }

    @staticmethod
    def extract_text_from_file(file_path: str, file_type: str) -> str:
        if file_type == "application/pdf" or file_path.endswith(".pdf"):
            return ContractService._extract_pdf_text(file_path)
        elif (
            file_type
            == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            or file_path.endswith(".docx")
        ):
            return ContractService._extract_docx_text(file_path)
        elif file_type == "text/plain" or file_path.endswith(".txt"):
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                return f.read()
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    @staticmethod
    def _extract_pdf_text(file_path: str) -> str:
        from PyPDF2 import PdfReader

        reader = PdfReader(file_path)
        text_parts = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
        return "\n\n".join(text_parts)

    @staticmethod
    def _extract_docx_text(file_path: str) -> str:
        from docx import Document

        doc = Document(file_path)
        text_parts = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        return "\n\n".join(text_parts)
