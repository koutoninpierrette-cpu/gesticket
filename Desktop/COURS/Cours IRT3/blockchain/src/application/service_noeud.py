from application.cas_utilisation.miner_bloc import MinerBloc
from application.cas_utilisation.recevoir_bloc import RecevoirBloc
from application.cas_utilisation.resoudre_consensus import ResoudreConsensus
from application.cas_utilisation.soumettre_transaction import SoumettreTransaction
from application.dto.resultat_minage import ResultatMinage
from application.ports.pair import IPair
from domaine.entites.bloc import Bloc
from domaine.entites.chaine import Chaine
from domaine.entites.noeud import Noeud
from domaine.entites.portefeuille import Portefeuille
from domaine.entites.transaction import Transaction
from domaine.resultat import Resultat


class ServiceNoeud(IPair):
    """Façade d'un nœud : relie son état (entité Noeud) aux cas d'utilisation."""

    def __init__(self, noeud: Noeud, soumettre: SoumettreTransaction, miner: MinerBloc,
                 recevoir: RecevoirBloc, resoudre: ResoudreConsensus):
        self._noeud = noeud
        self._soumettre = soumettre
        self._miner = miner
        self._recevoir = recevoir
        self._resoudre = resoudre

    # ── IPair ──
    @property
    def nom(self) -> str:
        return self._noeud.nom

    @property
    def en_ligne(self) -> bool:
        return self._noeud.en_ligne

    @property
    def chaine(self) -> Chaine:
        return self._noeud.chaine

    def soumettre_transaction(self, tx: Transaction) -> Resultat:
        return self._soumettre.executer(self._noeud, tx)

    def recevoir_bloc(self, bloc: Bloc) -> None:
        self._recevoir.executer(self._noeud, bloc)

    # ── opérations locales ──
    @property
    def portefeuille(self) -> Portefeuille:
        return self._noeud.portefeuille

    @property
    def taille_mempool(self) -> int:
        return len(self._noeud.mempool)

    def miner(self) -> ResultatMinage:
        return self._miner.executer(self._noeud)

    def resoudre(self) -> bool:
        return self._resoudre.executer(self._noeud)

    def mettre_hors_ligne(self) -> None:
        self._noeud.en_ligne = False

    def remettre_en_ligne(self) -> None:
        self._noeud.en_ligne = True
