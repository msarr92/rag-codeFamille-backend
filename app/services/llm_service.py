from typing import Dict, List

from openai import OpenAI

from app.config import settings


class LLMService:
    """
    Service 6 : Génération de réponse.
    Utilise les articles retrouvés pour produire une réponse sourcée.
    """

    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_CHAT_MODEL

    def generate_answer(
        self,
        question: str,
        sources: List[Dict]
    ) -> str:
        context = self._build_context(sources)

        system_prompt = """
Vous êtes un expert juridique spécialisé dans le Code de la Famille sénégalais.

Règles obligatoires :
1. Répondez uniquement avec les articles fournis dans le contexte.
2. Citez systématiquement les articles utilisés.
3. Mentionnez les pages quand elles sont disponibles.
4. Si la réponse n'est pas dans le contexte, dites clairement que les articles fournis ne permettent pas de répondre.
5. Répondez en français clair, pédagogique et structuré.
6. Ne donnez pas de conseil juridique personnel définitif ; présentez l'information issue du Code.
"""

        user_prompt = f"""
QUESTION DE L'UTILISATEUR :
{question}

ARTICLES PERTINENTS :
{context}

Répondez avec cette structure :
- Réponse
- Articles cités
- Limite éventuelle
"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            temperature=0.2
        )

        return response.choices[0].message.content

    def _build_context(self, sources: List[Dict]) -> str:
        parts = []

        for source in sources:
            article = source.get("id_article")
            titre = source.get("titre_article")
            page = source.get("page_debut")
            texte = source.get("texte")

            parts.append(
                f"Article {article} - {titre}\n"
                f"Page : {page}\n"
                f"Texte : {texte}\n"
            )

        return "\n---\n".join(parts)