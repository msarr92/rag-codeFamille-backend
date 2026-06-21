from typing import Dict, List

from sqlalchemy.orm import Session

from app.models import Article, Chunk, Document
from app.services.embedding_service import EmbeddingService
from app.services.segmentation_service import SegmentationService


class IndexationService:
    """
    Service 4 : Indexation.
    Stocke les articles, chunks et embeddings dans PostgreSQL.
    """

    def __init__(self):
        self.segmentation_service = SegmentationService()
        self.embedding_service = EmbeddingService()

    def index_articles(
        self,
        db: Session,
        filename: str,
        original_path: str,
        articles: List[Dict]
    ) -> Document:
        document = Document(
            filename=filename,
            original_path=original_path
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        chunks_data = self.segmentation_service.segment_articles(articles)

        texts = [chunk["texte"] for chunk in chunks_data]
        embeddings = self.embedding_service.embed_texts(texts)

        article_map = {}

        for article_data in articles:
            article = Article(
                document_id=document.id,
                id_article=article_data.get("id_article"),
                titre_article=article_data.get("titre_article"),
                texte=article_data.get("texte"),
                page_debut=article_data.get("page_debut"),
                page_fin=article_data.get("page_fin"),
                livre=article_data.get("livre"),
                chapitre=article_data.get("chapitre")
            )

            db.add(article)
            db.flush()

            article_map[article.id_article] = article

        for chunk_data, embedding in zip(chunks_data, embeddings):
            parent_article = article_map.get(chunk_data["id_article"])

            if not parent_article:
                continue

            chunk = Chunk(
                article_id=parent_article.id,
                chunk_id=chunk_data["chunk_id"],
                texte=chunk_data["texte"],
                page_debut=chunk_data.get("page_debut"),
                page_fin=chunk_data.get("page_fin"),
                livre=chunk_data.get("livre"),
                chapitre=chunk_data.get("chapitre"),
                embedding=embedding
            )

            db.add(chunk)

        db.commit()
        db.refresh(document)

        return document