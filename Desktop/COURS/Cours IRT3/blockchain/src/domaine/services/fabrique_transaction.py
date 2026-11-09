from domaine.entites.transaction import Transaction
from domaine.parametres import Parametres
from domaine.ports.horloge import IHorloge
from domaine.services.identifiant_transaction import IdentifiantTransaction


class FabriqueTransaction:
    """Crée les transactions émises par le réseau (récompense de minage, génèse)."""

    def __init__(self, identifiant: IdentifiantTransaction, horloge: IHorloge,
                 parametres: Parametres):
        self._identifiant = identifiant
        self._horloge = horloge
        self._p = parametres

    def recompense(self, destinataire: str, index_bloc: int) -> Transaction:
        return self._finaliser(Transaction(
            expediteur=self._p.emetteur_reseau,
            cle_publique="",
            destinataire=destinataire,
            montant=self._p.recompense,
            horodatage=round(self._horloge.maintenant(), 3),
            note=f"récompense du bloc {index_bloc}",
        ))

    def genese(self) -> Transaction:
        """Contenu fixe : tous les nœuds obtiennent exactement la même transaction."""
        return self._finaliser(Transaction(
            expediteur=self._p.emetteur_reseau,
            cle_publique="",
            destinataire=self._p.destinataire_genese,
            montant=0,
            horodatage=0,
            note="Bloc génèse : début de la chaîne",
        ))

    def _finaliser(self, tx: Transaction) -> Transaction:
        tx.id = self._identifiant.calculer(tx)
        tx.signature = None
        return tx
