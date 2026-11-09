from __future__ import annotations

from typing import Optional

from domaine.entites.portefeuille import Portefeuille
from domaine.entites.transaction import Transaction
from domaine.ports.generateur_aleatoire import IGenerateurAleatoire
from domaine.ports.horloge import IHorloge
from domaine.ports.service_signature import IServiceSignature
from domaine.services.identifiant_transaction import IdentifiantTransaction


class CreerTransaction:
    """Construit puis signe une transaction avec la clé privée du portefeuille."""

    def __init__(self, signature: IServiceSignature, identifiant: IdentifiantTransaction,
                 horloge: IHorloge, aleatoire: IGenerateurAleatoire):
        self._signature = signature
        self._identifiant = identifiant
        self._horloge = horloge
        self._aleatoire = aleatoire

    def executer(self, portefeuille: Portefeuille, destinataire: str, montant: int,
                 note: str = "", expediteur: Optional[str] = None) -> Transaction:
        # « expediteur » permet de simuler une usurpation d'identité dans la démo.
        tx = Transaction(
            expediteur=expediteur or portefeuille.adresse,
            cle_publique=portefeuille.cle_publique,
            destinataire=destinataire,
            montant=montant,
            horodatage=round(self._horloge.maintenant(), 3),
            note=note,
            nonce=self._aleatoire.jeton_hex(4),     # rend chaque transaction unique
        )
        tx.id = self._identifiant.calculer(tx)
        tx.signature = self._signature.signer(portefeuille.cle_privee, tx.id)
        return tx
