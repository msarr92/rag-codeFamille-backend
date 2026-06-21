import re
from typing import Dict, List

import fitz

from app.utils.text_cleaner import clean_text


class ExtractionService:
    """
    Service 1 : Extraction du PDF.
    Le service lit le PDF page par page et extrait les articles.
    """

    ARTICLE_PATTERN = re.compile(
        r"(?i)(?:Article|Art\.?)\s+([0-9]+[A-Za-z°\-]*)"
    )

    def extract_pages(self, pdf_path: str) -> List[Dict]:
        pages = []

        document = fitz.open(pdf_path)

        for index, page in enumerate(document):
            page_number = index + 1
            text = page.get_text("text")
            text = clean_text(text)

            pages.append({
                "page": page_number,
                "texte": text
            })

        document.close()
        return pages

    def extract_articles(self, pdf_path: str) -> List[Dict]:
        pages = self.extract_pages(pdf_path)

        raw_text_parts = []
        page_mapping = []

        for page in pages:
            text = page["texte"]
            start = len("\n".join(raw_text_parts))
            raw_text_parts.append(text)
            end = start + len(text)

            page_mapping.append({
                "page": page["page"],
                "start": start,
                "end": end
            })

        full_text = "\n".join(raw_text_parts)

        matches = list(self.ARTICLE_PATTERN.finditer(full_text))

        articles = []

        if not matches:
            return [{
                "id_article": "document",
                "titre_article": "Document complet",
                "texte": full_text,
                "page_debut": 1,
                "page_fin": pages[-1]["page"] if pages else 1,
                "livre": None,
                "chapitre": None
            }]

        for i, match in enumerate(matches):
            article_number = match.group(1)
            start = match.start()

            if i + 1 < len(matches):
                end = matches[i + 1].start()
            else:
                end = len(full_text)

            article_text = full_text[start:end].strip()

            page_debut = self._find_page_by_position(start, page_mapping)
            page_fin = self._find_page_by_position(end, page_mapping)

            titre_article = f"Article {article_number}"

            livre = self._detect_last_heading_before(full_text, start, "LIVRE")
            chapitre = self._detect_last_heading_before(full_text, start, "CHAPITRE")

            articles.append({
                "id_article": article_number,
                "titre_article": titre_article,
                "texte": article_text,
                "page_debut": page_debut,
                "page_fin": page_fin,
                "livre": livre,
                "chapitre": chapitre
            })

        return articles

    def _find_page_by_position(self, position: int, page_mapping: List[Dict]) -> int:
        for item in page_mapping:
            if item["start"] <= position <= item["end"]:
                return item["page"]

        if page_mapping:
            return page_mapping[-1]["page"]

        return 1

    def _detect_last_heading_before(
        self,
        text: str,
        position: int,
        keyword: str
    ) -> str | None:
        before = text[:position]
        lines = before.splitlines()

        for line in reversed(lines):
            line_upper = line.strip().upper()
            if line_upper.startswith(keyword):
                return line.strip()

        return None