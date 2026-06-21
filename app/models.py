from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector

from app.config import settings
from app.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_path = Column(String(500), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    articles = relationship(
        "Article",
        back_populates="document",
        cascade="all, delete-orphan"
    )


class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)

    id_article = Column(String(100), index=True)
    titre_article = Column(String(255))
    texte = Column(Text, nullable=False)

    page_debut = Column(Integer)
    page_fin = Column(Integer)

    livre = Column(String(255), nullable=True)
    chapitre = Column(String(255), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    document = relationship("Document", back_populates="articles")
    chunks = relationship(
        "Chunk",
        back_populates="article",
        cascade="all, delete-orphan"
    )


class Chunk(Base):
    __tablename__ = "chunks"

    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=False)

    chunk_id = Column(String(255), unique=True, index=True)
    texte = Column(Text, nullable=False)

    page_debut = Column(Integer)
    page_fin = Column(Integer)

    livre = Column(String(255), nullable=True)
    chapitre = Column(String(255), nullable=True)

    embedding = Column(Vector(settings.EMBEDDING_DIMENSION), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    article = relationship("Article", back_populates="chunks")