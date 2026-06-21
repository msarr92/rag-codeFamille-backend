from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ChatRequest, ChatResponse
from app.services.llm_service import LLMService
from app.services.search_service import SearchService


router = APIRouter(prefix="/api", tags=["Chatbot"])

search_service = SearchService()
llm_service = LLMService()


@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    sources = search_service.search(
        db=db,
        question=request.question,
        top_k=request.top_k
    )

    answer = llm_service.generate_answer(
        question=request.question,
        sources=sources
    )

    return {
        "question": request.question,
        "answer": answer,
        "sources": sources
    }