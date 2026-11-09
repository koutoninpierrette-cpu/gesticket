from application.ports.diffuseur import IDiffuseur
from domaine.entites.noeud import Noeud
from domaine.entites.transaction import Transaction
from domaine.resultat import Resultat
from domaine.services.calculateur_soldes import CalculateurSoldes
from domaine.services.validateur_transaction import ValidateurTransaction


class SoumettreTransaction:
    """Valide une transaction, la place en mempool puis la propage aux pairs."""

    def __init__(self, validateur_tx: ValidateurTransaction,
                 calculateur_soldes: CalculateurSoldes, diffuseur: IDiffuseur):
        self._validateur_tx = validateur_tx
        self._calculateur_soldes = calculateur_soldes
        self._diffuseur = diffuseur

    def executer(self, noeud: Noeud, tx: Transaction) -> Resultat:
        if not noeud.en_ligne:
            return Resultat.echec("nœud hors ligne")
        if noeud.mempool.contient(tx.id):
            return Resultat.succes("déjà connue")
        verification = self._validateur_tx.verifier(tx)
        if not verification.ok:
            return verification
        etat = self._calculateur_soldes.calculer(noeud.chaine)
        if etat.deja_vu(tx.id):
            return Resultat.echec("transaction déjà enregistrée dans la chaîne (tentative de rejeu)")
        disponible = etat.solde(tx.expediteur) - noeud.mempool.montant_en_attente(tx.expediteur)
        if disponible < tx.montant:
            return Resultat.echec("solde insuffisant")
        noeud.mempool.ajouter(tx)
        self._diffuseur.diffuser_transaction(noeud.nom, tx)
        return Resultat.succes("acceptée et propagée")
