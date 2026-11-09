from dataclasses import dataclass

from domaine.entites.bloc import Bloc


@dataclass(frozen=True)
class ResultatMinage:
    bloc: Bloc
    duree: float
