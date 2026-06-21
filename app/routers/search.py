from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import SearchRequest, SearchResponse
from app.services.search_service import SearchService


router = APIRouter(prefix="/api", tags=["Recherche"])

search_service = SearchService()


@router.post("/search", response_model=SearchResponse)
def search_articles(
    request: SearchRequest,
    db: Session = Depends(get_db)
):
    results = search_service.search(
        db=db,
        question=request.question,
        top_k=request.top_k
    )

    return {
        "question": request.question,
        "results": results
    }