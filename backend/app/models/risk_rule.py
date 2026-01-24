from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, func
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from app.database import Base


class RiskRule(Base):
    __tablename__ = "risk_rules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    clause_type = Column(String(100), nullable=True)
    pattern = Column(Text, nullable=True)
    keywords = Column(JSONB, nullable=True)
    risk_weight = Column(Float, default=1.0)
    severity = Column(String(50), default="medium")
    is_active = Column(Boolean, default=True)
    team_id = Column(
        Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=True
    )
    created_by = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    team = relationship("Team", back_populates="risk_rules")

    def __repr__(self) -> str:
        return f"<RiskRule(id={self.id}, name={self.name}, severity={self.severity})>"


class RiskScore(Base):
    __tablename__ = "risk_scores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    contract_id = Column(
        Integer, ForeignKey("contracts.id", ondelete="CASCADE"), nullable=False
    )
    clause_id = Column(
        Integer, ForeignKey("clauses.id", ondelete="CASCADE"), nullable=True
    )
    rule_id = Column(
        Integer, ForeignKey("risk_rules.id", ondelete="SET NULL"), nullable=True
    )
    score = Column(Float, nullable=False)
    severity = Column(String(50), nullable=False)
    explanation = Column(Text, nullable=True)
    matched_text = Column(Text, nullable=True)
    metadata_json = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self) -> str:
        return f"<RiskScore(contract_id={self.contract_id}, score={self.score})>"
