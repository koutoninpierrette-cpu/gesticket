from abc import ABC, abstractmethod


class IGenerateurAleatoire(ABC):
    @abstractmethod
    def jeton_hex(self, nb_octets: int) -> str:
        """Jeton aléatoire imprévisible, encodé en hexadécimal."""
