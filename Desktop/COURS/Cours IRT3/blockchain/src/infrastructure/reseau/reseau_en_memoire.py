from __future__ import annotations

from typing import Dict, List

from application.ports.diffuseur import IDiffuseur
from application.ports.pair import IPair
from domaine.entites.bloc import Bloc
from domaine.entites.transaction import Transaction


class ReseauEnMemoire(IDiffuseur):
    """Réseau pair-à-pair simulé dans un seul processus (gossip par appels directs)."""

    def __init__(self):
        self._pairs: Dict[str, IPair] = {}
        self._liens: Dict[str, List[str]] = {}

    def rejoindre(self, pair: IPair) -> None:
        self._pairs[pair.nom] = pair
        self._liens.setdefault(pair.nom, [])

    def connecter(self, a: str, b: str) -> None:
        if a == b:
            return
        for x, y in ((a, b), (b, a)):
            if y not in self._liens[x]:
                self._liens[x].append(y)

    def connecter_tous(self) -> None:
        noms = list(self._pairs)
        for i, a in enumerate(noms):
            for b in noms[i + 1:]:
                self.connecter(a, b)

    def pairs_de(self, nom_noeud: str) -> List[IPair]:
        return [self._pairs[n] for n in self._liens.get(nom_noeud, [])]

    def diffuser_transaction(self, emetteur: str, tx: Transaction) -> None:
        for pair in self.pairs_de(emetteur):
            pair.soumettre_transaction(tx)

    def diffuser_bloc(self, emetteur: str, bloc: Bloc) -> None:
        for pair in self.pairs_de(emetteur):
            pair.recevoir_bloc(bloc)
