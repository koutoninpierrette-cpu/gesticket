from domaine.entites.bloc import Bloc
from domaine.parametres import Parametres
from domaine.services.hacheur_bloc import HacheurBloc


class PreuveDeTravail:
    """Cherche un nonce dont le hash du bloc commence par « difficulté » zéros."""

    def __init__(self, hacheur_bloc: HacheurBloc, parametres: Parametres):
        self._hacheur_bloc = hacheur_bloc
        self._cible = parametres.cible

    def miner(self, bloc: Bloc) -> None:
        racine = self._hacheur_bloc.racine(bloc)
        bloc.nonce = 0
        while True:
            h = self._hacheur_bloc.calculer(bloc, racine)
            if h.startswith(self._cible):
                bloc.hash = h
                return
            bloc.nonce += 1

    def est_satisfaite(self, bloc: Bloc) -> bool:
        return bloc.hash.startswith(self._cible)
