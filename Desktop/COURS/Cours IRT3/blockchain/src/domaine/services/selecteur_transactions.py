from __future__ import annotations

from typing import Dict, List

from domaine.entites.etat_comptes import EtatComptes
from domaine.entites.transaction import Transaction


class SelecteurTransactions:
    """Choisit, par ancienneté, les transactions finançables à inclure dans un bloc."""

    def selectionner(self, candidates: List[Transaction], etat: EtatComptes) -> List[Transaction]:
        choisies: List[Transaction] = []
        depense: Dict[str, int] = {}
        for tx in candidates:
            deja = depense.get(tx.expediteur, 0)
            if etat.solde(tx.expediteur) - deja >= tx.montant:
                choisies.append(tx.copie())
                depense[tx.expediteur] = deja + tx.montant
        return choisies
