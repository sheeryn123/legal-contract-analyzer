from sqlalchemy import (
    Column, DateTime, Float, ForeignKey, Integer, String, Text, func
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from app.database import Base


class Contract(Base):
    __tablename__ = "contracts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False)
    filename = Column(String(500), nullable=False)
    file_path = Column(String(1000), nullable=False)
    file_type = Column(String(50), nullable=False)
    file_size = Column(Integer, nullable=False)
    raw_text = Column(Text, nullable=True)
    status = Column(String(50), default="uploaded", index=True)
    version = Column(Integer, default=1)
    parent_id = Column(
        Integer, ForeignKey("contracts.id", ondelete="SET NULL"), nullable=True
    )
    uploaded_by = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    team_id = Column(
        Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=True, index=True
    )
    overall_risk_score = Column(Float, nullable=True)
    risk_level = Column(String(50), nullable=True)
    summary = Column(Text, nullable=True)
    metadata_json = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    uploader = relationship("User", back_populates="contracts", foreign_keys=[uploaded_by])
    team = relationship("Team", back_populates="contracts")
    clauses = relationship("Clause", back_populates="contract", cascade="all, delete-orphan")
    entities = relationship("Entity", back_populates="contract", cascade="all, delete-orphan")
    parent = relationship("Contract", remote_side=[id], backref="versions")
    contract_versions = relationship(
        "ContractVersion", back_populates="contract", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Contract(id={self.id}, title={self.title}, status={self.status})>"


class ContractVersion(Base):
    __tablename__ = "contract_versions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    contract_id = Column(
        Integer, ForeignKey("contracts.id", ondelete="CASCADE"), nullable=False
    )
    version_number = Column(Integer, nullable=False)
    file_path = Column(String(1000), nullable=False)
    raw_text = Column(Text, nullable=True)
    changes_summary = Column(Text, nullable=True)
    change_count = Column(Integer, default=0)
    metadata_json = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    contract = relationship("Contract", back_populates="contract_versions")

    def __repr__(self) -> str:
        return f"<ContractVersion(contract_id={self.contract_id}, v={self.version_number})>"
