from domaine.entites.chaine import Chaine
from domaine.entites.etat_comptes import EtatComptes
from domaine.resultat import Resultat
from domaine.services.applicateur_bloc import ApplicateurBloc
from domaine.services.fabrique_bloc import FabriqueBloc
from domaine.services.hacheur_bloc import HacheurBloc
from domaine.services.preuve_de_travail import PreuveDeTravail


class ValidateurChaine:
    """Immuabilité : vérifie chaînage, hashs, preuve de travail et transactions."""

    def __init__(self, fabrique_bloc: FabriqueBloc, hacheur_bloc: HacheurBloc,
                 preuve: PreuveDeTravail, applicateur: ApplicateurBloc):
        self._fabrique_bloc = fabrique_bloc
        self._hacheur_bloc = hacheur_bloc
        self._preuve = preuve
        self._applicateur = applicateur

    def valider(self, chaine: Chaine) -> Resultat:
        genese = self._fabrique_bloc.genese()
        if (len(chaine) == 0 or chaine[0].hash != genese.hash
                or self._hacheur_bloc.calculer(chaine[0]) != chaine[0].hash):
            return Resultat.echec("bloc génèse invalide")

        etat = EtatComptes()
        for i in range(1, len(chaine)):
            bloc, precedent = chaine[i], chaine[i - 1]
            if bloc.index != i:
                return Resultat.echec(f"Bloc {i} : index incohérent")
            if bloc.hash_precedent != precedent.hash:
                return Resultat.echec(
                    f"Bloc {i} : chaînage rompu (hash précédent ≠ hash du bloc {i - 1})")
            if self._hacheur_bloc.calculer(bloc) != bloc.hash:
                return Resultat.echec(f"Bloc {i} : hash invalide, le contenu a été modifié")
            if not self._preuve.est_satisfaite(bloc):
                return Resultat.echec(f"Bloc {i} : preuve de travail insuffisante")
            application = self._applicateur.appliquer(bloc, etat)
            if not application.ok:
                return Resultat.echec(f"Bloc {i} : {application.raison}")
        return Resultat.succes("chaîne valide")
