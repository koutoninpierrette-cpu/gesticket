from __future__ import annotations

import json
from typing import Optional

from domaine.entites.bloc import Bloc
from domaine.ports.hacheur import IHacheur
from domaine.services.arbre_merkle import ArbreMerkle


class HacheurBloc:
    """Calcule le hash d'un bloc à partir de son en-tête (qui inclut la racine de Merkle)."""

    def __init__(self, hacheur: IHacheur, merkle: ArbreMerkle):
        self._hacheur = hacheur
        self._merkle = merkle

    def racine(self, bloc: Bloc) -> str:
        return self._merkle.racine(bloc.transactions)

    def calculer(self, bloc: Bloc, racine: Optional[str] = None) -> str:
        racine = racine or self.racine(bloc)
        return self._hacheur.hacher(json.dumps(bloc.entete(racine)))
