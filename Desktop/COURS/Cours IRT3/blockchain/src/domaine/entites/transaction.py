from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple


@dataclass
class Transaction:
    """Transfert de valeur signé d'une adresse vers une autre."""
    expediteur: str
    cle_publique: str
    destinataire: str
    montant: int
    horodatage: float
    note: str = ""
    nonce: Optional[str] = None
    id: str = ""
    signature: Optional[Tuple[int, int]] = None

    def corps(self) -> Dict[str, Any]:
        """Données couvertes par l'identifiant et donc par la signature."""
        return {
            "expediteur": self.expediteur,
            "cle_publique": self.cle_publique,
            "destinataire": self.destinataire,
            "montant": self.montant,
            "horodatage": self.horodatage,
            "note": self.note,
            "nonce": self.nonce,
        }

    def copie(self) -> "Transaction":
        return copy.deepcopy(self)
