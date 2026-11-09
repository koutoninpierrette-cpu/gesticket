from domaine.entites.bloc import Bloc
from domaine.entites.etat_comptes import EtatComptes
from domaine.parametres import Parametres
from domaine.resultat import Resultat
from domaine.services.identifiant_transaction import IdentifiantTransaction
from domaine.services.validateur_transaction import ValidateurTransaction


class ApplicateurBloc:
    """Vérifie les transactions d'un bloc et les applique à l'état des comptes."""

    def __init__(self, validateur_tx: ValidateurTransaction,
                 identifiant: IdentifiantTransaction, parametres: Parametres):
        self._validateur_tx = validateur_tx
        self._identifiant = identifiant
        self._p = parametres

    def appliquer(self, bloc: Bloc, etat: EtatComptes) -> Resultat:
        if not bloc.transactions or bloc.transactions[0].expediteur != self._p.emetteur_reseau:
            return Resultat.echec("transaction de récompense manquante")
        cb = bloc.transactions[0]
        if (cb.montant != self._p.recompense or cb.destinataire != bloc.mineur
                or cb.id != self._identifiant.calculer(cb)):
            return Resultat.echec("récompense invalide")
        etat.crediter(cb.destinataire, cb.montant)
        etat.marquer_vu(cb.id)

        for tx in bloc.transactions[1:]:
            if tx.expediteur == self._p.emetteur_reseau:
                return Resultat.echec("récompense en double")
            verification = self._validateur_tx.verifier(tx)
            if not verification.ok:
                return Resultat.echec(f"transaction {tx.id[:8]}… : {verification.raison}")
            if etat.deja_vu(tx.id):
                return Resultat.echec("transaction rejouée")
            if etat.solde(tx.expediteur) < tx.montant:
                return Resultat.echec("solde insuffisant")
            etat.debiter(tx.expediteur, tx.montant)
            etat.crediter(tx.destinataire, tx.montant)
            etat.marquer_vu(tx.id)
        return Resultat.succes()
