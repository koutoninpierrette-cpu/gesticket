from domaine.entites.transaction import Transaction
from domaine.ports.service_signature import IServiceSignature
from domaine.resultat import Resultat
from domaine.services.identifiant_transaction import IdentifiantTransaction
from domaine.services.service_adresse import ServiceAdresse


class ValidateurTransaction:
    """Vérifie l'intégrité et l'authenticité d'une transaction utilisateur."""

    def __init__(self, identifiant: IdentifiantTransaction,
                 signature: IServiceSignature, adresses: ServiceAdresse):
        self._identifiant = identifiant
        self._signature = signature
        self._adresses = adresses

    def verifier(self, tx: Transaction) -> Resultat:
        try:
            if tx.id != self._identifiant.calculer(tx):
                return Resultat.echec("contenu modifié après signature")
            if isinstance(tx.montant, bool) or not isinstance(tx.montant, int) or tx.montant <= 0:
                return Resultat.echec("montant invalide")
            if not self._signature.cle_publique_valide(tx.cle_publique):
                return Resultat.echec("clé publique hors de la courbe")
            if self._adresses.depuis_cle_publique(tx.cle_publique) != tx.expediteur:
                return Resultat.echec("la clé publique ne correspond pas à l'adresse de l'expéditeur")
            if not self._signature.verifier(tx.cle_publique, tx.id, tx.signature):
                return Resultat.echec("signature invalide")
            return Resultat.succes()
        except (AttributeError, TypeError, ValueError):
            return Resultat.echec("transaction mal formée")
