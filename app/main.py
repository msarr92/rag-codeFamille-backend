import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.routers import chat, ingestion, search


app = FastAPI(
    title=settings.APP_NAME,
    description="Backend RAG pour chatbot juridique du Code de la Famille Sénégalais",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

app.mount(
    "/static",
    StaticFiles(directory=settings.UPLOAD_DIR),
    name="static"
)

app.include_router(ingestion.router)
app.include_router(search.router)
app.include_router(chat.router)


@app.get("/")
def root():
    return {
        "message": "Bienvenue sur l'API RAG Code de la Famille Sénégalais",
        "docs": "/docs"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME
    }