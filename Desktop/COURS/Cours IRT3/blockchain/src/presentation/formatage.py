def court(texte: str, n: int = 10) -> str:
    """Abrège un hash ou une adresse pour l'affichage."""
    return texte if len(texte) <= n else texte[:n] + "…"
