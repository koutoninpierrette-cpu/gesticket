from __future__ import annotations

import copy
from typing import Iterable, Iterator, List

from domaine.entites.bloc import Bloc


class Chaine:
    """Suite ordonnée de blocs, du bloc génèse jusqu'à la tête."""

    def __init__(self, blocs: Iterable[Bloc]):
        self._blocs: List[Bloc] = list(blocs)

    def __len__(self) -> int:
        return len(self._blocs)

    def __getitem__(self, index: int) -> Bloc:
        return self._blocs[index]

    def __iter__(self) -> Iterator[Bloc]:
        return iter(self._blocs)

    @property
    def tete(self) -> Bloc:
        return self._blocs[-1]

    @property
    def hauteur(self) -> int:
        return len(self._blocs) - 1

    def contient(self, hash_bloc: str) -> bool:
        return any(b.hash == hash_bloc for b in self._blocs)

    def ajouter(self, bloc: Bloc) -> None:
        self._blocs.append(bloc)

    def avec(self, bloc: Bloc) -> "Chaine":
        """Chaîne candidate contenant un bloc de plus (celle-ci n'est pas modifiée)."""
        return Chaine(self._blocs + [bloc])

    def copie(self) -> "Chaine":
        return copy.deepcopy(self)
