from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import List

from domaine.entites.transaction import Transaction


@dataclass
class Bloc:
    """Bloc de la chaîne : un lot de transactions relié au bloc précédent."""
    index: int
    horodatage: float
    transactions: List[Transaction] = field(default_factory=list)
    hash_precedent: str = "0"
    mineur: str = ""
    nonce: int = 0
    hash: str = ""

    def entete(self, racine_merkle: str) -> list:
        return [self.index, self.horodatage, racine_merkle,
                self.hash_precedent, self.mineur, self.nonce]

    def copie(self) -> "Bloc":
        return copy.deepcopy(self)
