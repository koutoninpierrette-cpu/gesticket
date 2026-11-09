import json

from domaine.entites.transaction import Transaction
from domaine.ports.hacheur import IHacheur


class IdentifiantTransaction:
    """Calcule l'identifiant d'une transaction : empreinte de son corps sérialisé."""

    def __init__(self, hacheur: IHacheur):
        self._hacheur = hacheur

    def calculer(self, tx: Transaction) -> str:
        return self._hacheur.hacher(json.dumps(tx.corps(), sort_keys=True))
