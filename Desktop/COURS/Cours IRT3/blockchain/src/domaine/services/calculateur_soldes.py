from domaine.entites.chaine import Chaine
from domaine.entites.etat_comptes import EtatComptes
from domaine.services.applicateur_bloc import ApplicateurBloc


class CalculateurSoldes:
    """Reconstruit l'état des comptes en rejouant tous les blocs après la génèse."""

    def __init__(self, applicateur: ApplicateurBloc):
        self._applicateur = applicateur

    def calculer(self, chaine: Chaine) -> EtatComptes:
        etat = EtatComptes()
        for bloc in list(chaine)[1:]:
            self._applicateur.appliquer(bloc, etat)
        return etat
