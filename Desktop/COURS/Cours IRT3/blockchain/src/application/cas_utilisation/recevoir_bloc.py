from application.cas_utilisation.resoudre_consensus import ResoudreConsensus
from application.ports.diffuseur import IDiffuseur
from domaine.entites.bloc import Bloc
from domaine.entites.noeud import Noeud
from domaine.services.validateur_chaine import ValidateurChaine


class RecevoirBloc:
    """Ajoute un bloc reçu s'il prolonge la chaîne locale, sinon déclenche le consensus."""

    def __init__(self, validateur_chaine: ValidateurChaine,
                 resoudre: ResoudreConsensus, diffuseur: IDiffuseur):
        self._validateur_chaine = validateur_chaine
        self._resoudre = resoudre
        self._diffuseur = diffuseur

    def executer(self, noeud: Noeud, bloc: Bloc) -> None:
        if not noeud.en_ligne or noeud.chaine.contient(bloc.hash):
            return
        prolonge = (bloc.index == len(noeud.chaine)
                    and bloc.hash_precedent == noeud.chaine.tete.hash)
        if prolonge and self._validateur_chaine.valider(noeud.chaine.avec(bloc)).ok:
            noeud.ajouter_bloc(bloc.copie())
            self._diffuseur.diffuser_bloc(noeud.nom, bloc)
            return
        self._resoudre.executer(noeud)      # fork, retard ou chaîne locale corrompue
