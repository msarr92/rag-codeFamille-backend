import re


def clean_text(text: str) -> str:
    """
    Nettoie le texte extrait du PDF.
    """
    if not text:
        return ""

    text = text.replace("\u00a0", " ")
    text = text.replace("￾", "-")

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    text = remove_headers_footers(text)

    return text.strip()


def remove_headers_footers(text: str) -> str:
    """
    Supprime les éléments répétitifs probables.
    """
    lines = text.splitlines()
    cleaned_lines = []

    for line in lines:
        line_strip = line.strip()

        if not line_strip:
            cleaned_lines.append("")
            continue

        lower = line_strip.lower()

        if "projet rag" in lower:
            continue

        if "page " in lower and "/" in lower:
            continue

        if "m. assane ba" in lower:
            continue

        cleaned_lines.append(line_strip)

    return "\n".join(cleaned_lines)


def count_tokens_simple(text: str) -> int:
    """
    Approximation simple du nombre de tokens.
    """
    if not text:
        return 0

    return len(text.split())