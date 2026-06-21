import os
import shutil
from typing import List

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Article
from app.schemas import ArticleSchema, IndexRequest, VectorizeRequest
from app.services.embedding_service import EmbeddingService
from app.services.extraction_service import ExtractionService
from app.services.indexation_service import IndexationService
from app.services.segmentation_service import SegmentationService


router = APIRouter(prefix="/api", tags=["Ingestion"])

extraction_service = ExtractionService()
segmentation_service = SegmentationService()
embedding_service = EmbeddingService()
indexation_service = IndexationService()


@router.post("/extract")
async def extract_pdf(file: UploadFile = File(...)):
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    articles = extraction_service.extract_articles(file_path)

    return {
        "filename": file.filename,
        "total_articles": len(articles),
        "articles": articles
    }


@router.post("/segment")
def segment_articles(articles: List[ArticleSchema]):
    articles_dict = [article.model_dump() for article in articles]
    chunks = segmentation_service.segment_articles(articles_dict)

    return {
        "total_chunks": len(chunks),
        "chunks": chunks
    }


@router.post("/vectorize")
def vectorize_chunks(request: VectorizeRequest):
    chunks = [chunk.model_dump() for chunk in request.chunks]
    texts = [chunk["texte"] for chunk in chunks]

    embeddings = embedding_service.embed_texts(texts)

    for chunk, embedding in zip(chunks, embeddings):
        chunk["embedding"] = embedding

    return {
        "total_vectors": len(chunks),
        "chunks": chunks
    }


@router.post("/index")
def index_articles(
    request: IndexRequest,
    db: Session = Depends(get_db)
):
    articles = [article.model_dump() for article in request.articles]

    document = indexation_service.index_articles(
        db=db,
        filename=request.filename,
        original_path=f"{settings.UPLOAD_DIR}/{request.filename}",
        articles=articles
    )

    return {
        "message": "Document indexé avec succès",
        "document_id": document.id,
        "filename": document.filename
    }


@router.post("/index-file")
async def index_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    articles = extraction_service.extract_articles(file_path)

    document = indexation_service.index_articles(
        db=db,
        filename=file.filename,
        original_path=file_path,
        articles=articles
    )

    return {
        "message": "PDF extrait, segmenté, vectorisé et indexé avec succès",
        "document_id": document.id,
        "filename": file.filename,
        "total_articles": len(articles)
    }


@router.get("/articles")
def list_articles(db: Session = Depends(get_db)):
    articles = db.query(Article).order_by(Article.id.asc()).all()

    return [
        {
            "id": article.id,
            "id_article": article.id_article,
            "titre_article": article.titre_article,
            "page_debut": article.page_debut,
            "page_fin": article.page_fin,
            "livre": article.livre,
            "chapitre": article.chapitre
        }
        for article in articles
    ]