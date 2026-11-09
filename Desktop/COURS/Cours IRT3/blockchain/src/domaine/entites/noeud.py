from __future__ import annotations

from domaine.entites.bloc import Bloc
from domaine.entites.chaine import Chaine
from domaine.entites.mempool import Mempool
from domaine.entites.portefeuille import Portefeuille


class Noeud:
    """État d'un nœud : sa propre copie de la chaîne, sa mempool, sa disponibilité."""

    def __init__(self, nom: str, portefeuille: Portefeuille, genese: Bloc):
        self.nom = nom
        self.portefeuille = portefeuille
        self.chaine = Chaine([genese])
        self.mempool = Mempool()
        self.en_ligne = True

    def ajouter_bloc(self, bloc: Bloc) -> None:
        self.chaine.ajouter(bloc)
        self.mempool.retirer_bloc(bloc)

    def adopter_chaine(self, chaine: Chaine) -> None:
        self.chaine = chaine
        for bloc in chaine:
            self.mempool.retirer_bloc(bloc)
