from abc import ABC, abstractmethod


class IHacheur(ABC):
    """Fonction de hachage cryptographique (texte → empreinte hexadécimale)."""

    @abstractmethod
    def hacher(self, texte: str) -> str: ...
