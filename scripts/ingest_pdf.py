import os
import shutil
import sys

from app.config import settings
from app.database import SessionLocal
from app.services.extraction_service import ExtractionService
from app.services.indexation_service import IndexationService


def ingest_pdf(pdf_path: str):
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"Fichier introuvable : {pdf_path}")

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    filename = os.path.basename(pdf_path)
    destination_path = os.path.join(settings.UPLOAD_DIR, filename)

    if os.path.abspath(pdf_path) != os.path.abspath(destination_path):
        shutil.copyfile(pdf_path, destination_path)

    extraction_service = ExtractionService()
    indexation_service = IndexationService()

    print("Extraction du PDF...")
    articles = extraction_service.extract_articles(destination_path)
    print(f"{len(articles)} article(s) extrait(s).")

    db = SessionLocal()

    try:
        print("Indexation dans PostgreSQL...")
        document = indexation_service.index_articles(
            db=db,
            filename=filename,
            original_path=destination_path,
            articles=articles
        )

        print("Indexation terminée.")
        print(f"Document ID : {document.id}")
        print(f"Fichier : {document.filename}")

    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Utilisation : python scripts/ingest_pdf.py chemin/vers/fichier.pdf")
        sys.exit(1)

    ingest_pdf(sys.argv[1])