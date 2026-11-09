from __future__ import annotations

from typing import Dict, List

from domaine.entites.bloc import Bloc
from domaine.entites.transaction import Transaction


class Mempool:
    """Transactions validées en attente d'être incluses dans un bloc."""

    def __init__(self):
        self._transactions: Dict[str, Transaction] = {}

    def __len__(self) -> int:
        return len(self._transactions)

    def contient(self, id_tx: str) -> bool:
        return id_tx in self._transactions

    def ajouter(self, tx: Transaction) -> None:
        self._transactions[tx.id] = tx.copie()

    def retirer_bloc(self, bloc: Bloc) -> None:
        for tx in bloc.transactions:
            self._transactions.pop(tx.id, None)

    def montant_en_attente(self, adresse: str) -> int:
        return sum(t.montant for t in self._transactions.values() if t.expediteur == adresse)

    def par_anciennete(self) -> List[Transaction]:
        return sorted(self._transactions.values(), key=lambda t: t.horodatage)
