from typing import Dict, List

from app.utils.text_cleaner import count_tokens_simple


class SegmentationService:
    """
    Service 2 : Segmentation.
    Chaque article devient un chunk.
    Si l'article est long, on le découpe en plusieurs chunks.
    """

    def __init__(self, max_tokens: int = 500, overlap: int = 80):
        self.max_tokens = max_tokens
        self.overlap = overlap

    def segment_articles(self, articles: List[Dict]) -> List[Dict]:
        chunks = []

        for article in articles:
            article_tokens = article["texte"].split()

            if len(article_tokens) <= self.max_tokens:
                chunk_id = f"art_{article['id_article']}_chunk_1"

                chunks.append({
                    "chunk_id": chunk_id,
                    "id_article": article["id_article"],
                    "titre_article": article.get("titre_article"),
                    "texte": article["texte"],
                    "page_debut": article.get("page_debut"),
                    "page_fin": article.get("page_fin"),
                    "livre": article.get("livre"),
                    "chapitre": article.get("chapitre"),
                    "tokens": count_tokens_simple(article["texte"])
                })

            else:
                chunks.extend(self._split_long_article(article))

        return chunks

    def _split_long_article(self, article: Dict) -> List[Dict]:
        words = article["texte"].split()
        chunks = []

        start = 0
        chunk_number = 1

        while start < len(words):
            end = start + self.max_tokens
            chunk_words = words[start:end]
            chunk_text = " ".join(chunk_words)

            chunk_id = f"art_{article['id_article']}_chunk_{chunk_number}"

            chunks.append({
                "chunk_id": chunk_id,
                "id_article": article["id_article"],
                "titre_article": article.get("titre_article"),
                "texte": chunk_text,
                "page_debut": article.get("page_debut"),
                "page_fin": article.get("page_fin"),
                "livre": article.get("livre"),
                "chapitre": article.get("chapitre"),
                "tokens": count_tokens_simple(chunk_text)
            })

            chunk_number += 1

            if end >= len(words):
                break

            start = end - self.overlap

        return chunks