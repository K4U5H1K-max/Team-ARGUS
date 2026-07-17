"""
SQLAlchemy models for the Knowledge Engine (Phase 5).

Stores historical incidents, regulations, SOPs, and their vector embeddings.
"""

from typing import Any
from sqlalchemy import JSON, String, Text, Integer, Float
from sqlalchemy.orm import Mapped, mapped_column
from pgvector.sqlalchemy import Vector

from app.database.base import Base, TimestampMixin, UUIDMixin


class KnowledgeDocument(Base, UUIDMixin, TimestampMixin):
    """
    Represents a full source document (e.g., OISD-STD-105, Incident Report #442).
    """
    __tablename__ = "knowledge_documents"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    source_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True) # "Incident", "Regulation", "SOP"
    version: Mapped[str] = mapped_column(String(50), nullable=True)
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    
    # E.g. "active", "superseded"
    status: Mapped[str] = mapped_column(String(50), default="active", index=True)


class KnowledgeChunk(Base, UUIDMixin, TimestampMixin):
    """
    Represents a searchable chunk of a KnowledgeDocument, embedded for vector search.
    """
    __tablename__ = "knowledge_chunks"

    document_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    
    # E.g. Plant, Zone, Equipment Type, Hazard Type
    metadata_filters: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    
    # 768 dimensions for BAAI/bge-base-en-v1.5
    embedding: Mapped[Any] = mapped_column(Vector(768), nullable=True)
