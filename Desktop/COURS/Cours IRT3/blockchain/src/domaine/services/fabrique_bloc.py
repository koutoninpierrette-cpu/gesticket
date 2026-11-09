from __future__ import annotations

from typing import List, Optional

from domaine.entites.bloc import Bloc
from domaine.entites.transaction import Transaction
from domaine.services.fabrique_transaction import FabriqueTransaction
from domaine.services.hacheur_bloc import HacheurBloc
from domaine.services.preuve_de_travail import PreuveDeTravail


class FabriqueBloc:
    """Construit les blocs (dont le bloc génèse, commun à tous les nœuds)."""

    def __init__(self, hacheur_bloc: HacheurBloc, preuve: PreuveDeTravail,
                 fabrique_tx: FabriqueTransaction):
        self._hacheur_bloc = hacheur_bloc
        self._preuve = preuve
        self._fabrique_tx = fabrique_tx
        self._genese: Optional[Bloc] = None

    def creer(self, index: int, horodatage: float, transactions: List[Transaction],
              hash_precedent: str, mineur: str = "") -> Bloc:
        bloc = Bloc(index, horodatage, list(transactions), hash_precedent, mineur)
        bloc.hash = self._hacheur_bloc.calculer(bloc)
        return bloc

    def genese(self) -> Bloc:
        """Bloc 0 : pas de prédécesseur (« 0 »), un message fondateur, miné comme les autres."""
        if self._genese is None:
            bloc = self.creer(0, 0, [self._fabrique_tx.genese()], "0", "")
            self._preuve.miner(bloc)
            self._genese = bloc
        return self._genese.copie()
