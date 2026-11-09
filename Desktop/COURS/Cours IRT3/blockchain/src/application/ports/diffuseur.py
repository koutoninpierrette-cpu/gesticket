from abc import ABC, abstractmethod
from typing import List

from application.ports.pair import IPair
from domaine.entites.bloc import Bloc
from domaine.entites.transaction import Transaction


class IDiffuseur(ABC):
    """Transport réseau (gossip) : les cas d'utilisation ignorent comment il est réalisé."""

    @abstractmethod
    def pairs_de(self, nom_noeud: str) -> List[IPair]: ...

    @abstractmethod
    def diffuser_transaction(self, emetteur: str, tx: Transaction) -> None: ...

    @abstractmethod
    def diffuser_bloc(self, emetteur: str, bloc: Bloc) -> None: ...
