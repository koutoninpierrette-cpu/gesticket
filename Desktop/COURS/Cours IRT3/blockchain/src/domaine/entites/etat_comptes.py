from __future__ import annotations

from typing import Dict, Set


class EtatComptes:
    """Soldes et transactions déjà enregistrées, reconstruits en rejouant la chaîne."""

    def __init__(self):
        self._soldes: Dict[str, int] = {}
        self._vus: Set[str] = set()

    def solde(self, adresse: str) -> int:
        return self._soldes.get(adresse, 0)

    def crediter(self, adresse: str, montant: int) -> None:
        self._soldes[adresse] = self.solde(adresse) + montant

    def debiter(self, adresse: str, montant: int) -> None:
        self._soldes[adresse] = self.solde(adresse) - montant

    def marquer_vu(self, id_tx: str) -> None:
        self._vus.add(id_tx)

    def deja_vu(self, id_tx: str) -> bool:
        return id_tx in self._vus

    @property
    def soldes(self) -> Dict[str, int]:
        return dict(self._soldes)
