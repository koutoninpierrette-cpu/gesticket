from __future__ import annotations

from typing import List

from domaine.entites.transaction import Transaction
from domaine.ports.hacheur import IHacheur
from domaine.services.identifiant_transaction import IdentifiantTransaction


class ArbreMerkle:
    """Résume toutes les transactions d'un bloc en une seule empreinte (racine de Merkle)."""

    def __init__(self, hacheur: IHacheur, identifiant: IdentifiantTransaction):
        self._hacheur = hacheur
        self._identifiant = identifiant

    def racine(self, transactions: List[Transaction]) -> str:
        niveau = [self._identifiant.calculer(t) for t in transactions] or [self._hacheur.hacher("")]
        while len(niveau) > 1:
            if len(niveau) % 2:
                niveau.append(niveau[-1])
            niveau = [self._hacheur.hacher(niveau[i] + niveau[i + 1])
                      for i in range(0, len(niveau), 2)]
        return niveau[0]
