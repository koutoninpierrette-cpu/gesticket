from abc import ABC, abstractmethod


class IHorloge(ABC):
    @abstractmethod
    def maintenant(self) -> float:
        """Temps courant en secondes depuis l'epoch."""
