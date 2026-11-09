from abc import ABC, abstractmethod

from domaine.entites.bloc import Bloc
from domaine.entites.chaine import Chaine
from domaine.entites.transaction import Transaction
from domaine.resultat import Resultat


class IPair(ABC):
    """Ce qu'un nœud expose aux autres nœuds du réseau (ISP : rien de plus)."""

    @property
    @abstractmethod
    def nom(self) -> str: ...

    @property
    @abstractmethod
    def en_ligne(self) -> bool: ...

    @property
    @abstractmethod
    def chaine(self) -> Chaine: ...

    @abstractmethod
    def soumettre_transaction(self, tx: Transaction) -> Resultat: ...

    @abstractmethod
    def recevoir_bloc(self, bloc: Bloc) -> None: ...
