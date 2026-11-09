from application.dto.resultat_minage import ResultatMinage
from application.ports.diffuseur import IDiffuseur
from domaine.entites.noeud import Noeud
from domaine.ports.horloge import IHorloge
from domaine.services.calculateur_soldes import CalculateurSoldes
from domaine.services.fabrique_bloc import FabriqueBloc
from domaine.services.fabrique_transaction import FabriqueTransaction
from domaine.services.preuve_de_travail import PreuveDeTravail
from domaine.services.selecteur_transactions import SelecteurTransactions


class MinerBloc:
    """Assemble un bloc depuis la mempool, effectue la preuve de travail et le diffuse."""

    def __init__(self, calculateur_soldes: CalculateurSoldes, selecteur: SelecteurTransactions,
                 fabrique_tx: FabriqueTransaction, fabrique_bloc: FabriqueBloc,
                 preuve: PreuveDeTravail, horloge: IHorloge, diffuseur: IDiffuseur):
        self._calculateur_soldes = calculateur_soldes
        self._selecteur = selecteur
        self._fabrique_tx = fabrique_tx
        self._fabrique_bloc = fabrique_bloc
        self._preuve = preuve
        self._horloge = horloge
        self._diffuseur = diffuseur

    def executer(self, noeud: Noeud) -> ResultatMinage:
        etat = self._calculateur_soldes.calculer(noeud.chaine)
        choisies = self._selecteur.selectionner(noeud.mempool.par_anciennete(), etat)
        index = len(noeud.chaine)
        adresse = noeud.portefeuille.adresse
        bloc = self._fabrique_bloc.creer(
            index,
            round(self._horloge.maintenant(), 3),
            [self._fabrique_tx.recompense(adresse, index)] + choisies,
            noeud.chaine.tete.hash,
            adresse,
        )
        debut = self._horloge.maintenant()
        self._preuve.miner(bloc)
        duree = self._horloge.maintenant() - debut
        noeud.ajouter_bloc(bloc)
        self._diffuseur.diffuser_bloc(noeud.nom, bloc)
        return ResultatMinage(bloc, duree)
