from typing import List, Optional

from pydantic import BaseModel


class ArticleSchema(BaseModel):
    id_article: str
    titre_article: Optional[str] = None
    texte: str
    page_debut: Optional[int] = None
    page_fin: Optional[int] = None
    livre: Optional[str] = None
    chapitre: Optional[str] = None


class ChunkSchema(BaseModel):
    chunk_id: str
    id_article: str
    titre_article: Optional[str] = None
    texte: str
    page_debut: Optional[int] = None
    page_fin: Optional[int] = None
    livre: Optional[str] = None
    chapitre: Optional[str] = None
    tokens: Optional[int] = None


class VectorizeRequest(BaseModel):
    chunks: List[ChunkSchema]


class IndexRequest(BaseModel):
    filename: str
    articles: List[ArticleSchema]


class SearchRequest(BaseModel):
    question: str
    top_k: int = 4


class SourceSchema(BaseModel):
    id_article: str
    titre_article: Optional[str] = None
    page_debut: Optional[int] = None
    page_fin: Optional[int] = None
    livre: Optional[str] = None
    chapitre: Optional[str] = None
    score: float
    source_url: Optional[str] = None
    texte: str


class SearchResponse(BaseModel):
    question: str
    results: List[SourceSchema]


class ChatRequest(BaseModel):
    question: str
    top_k: int = 4


class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: List[SourceSchema]