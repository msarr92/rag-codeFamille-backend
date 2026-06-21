from typing import Dict, List

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Article, Chunk
from app.services.embedding_service import EmbeddingService


class SearchService:
    """
    Service 5 : Recherche.
    Reçoit une question, calcule son embedding,
    puis cherche les chunks les plus proches dans PostgreSQL.
    """

    def __init__(self):
        self.embedding_service = EmbeddingService()

    def search(
        self,
        db: Session,
        question: str,
        top_k: int = 4
    ) -> List[Dict]:
        question_embedding = self.embedding_service.embed_text(question)

        distance = Chunk.embedding.cosine_distance(question_embedding).label("distance")

        stmt = (
            select(Chunk, Article, distance)
            .join(Article, Chunk.article_id == Article.id)
            .where(Chunk.embedding.isnot(None))
            .order_by(distance)
            .limit(top_k)
        )

        rows = db.execute(stmt).all()

        results = []

        for chunk, article, dist in rows:
            score = 1 - float(dist)

            source_url = None

            if article.document and article.document.filename and chunk.page_debut:
                source_url = (
                    f"{settings.PDF_BASE_URL}/"
                    f"{article.document.filename}#page={chunk.page_debut}"
                )

            results.append({
                "id_article": article.id_article,
                "titre_article": article.titre_article,
                "page_debut": chunk.page_debut,
                "page_fin": chunk.page_fin,
                "livre": chunk.livre,
                "chapitre": chunk.chapitre,
                "score": score,
                "source_url": source_url,
                "texte": chunk.texte
            })

        return results