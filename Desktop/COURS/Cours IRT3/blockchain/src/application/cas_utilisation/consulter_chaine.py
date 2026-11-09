from __future__ import annotations

from typing import Dict, List

from application.dto.ligne_historique import LigneHistorique
from domaine.entites.chaine import Chaine
from domaine.resultat import Resultat
from domaine.services.calculateur_soldes import CalculateurSoldes
from domaine.services.validateur_chaine import ValidateurChaine


class ConsulterChaine:
    """Requêtes en lecture seule : validité, soldes, historique d'un compte (traçabilité)."""

    def __init__(self, validateur_chaine: ValidateurChaine, calculateur_soldes: CalculateurSoldes):
        self._validateur_chaine = validateur_chaine
        self._calculateur_soldes = calculateur_soldes

    def valider(self, chaine: Chaine) -> Resultat:
        return self._validateur_chaine.valider(chaine)

    def soldes(self, chaine: Chaine) -> Dict[str, int]:
        return self._calculateur_soldes.calculer(chaine).soldes

    def historique(self, chaine: Chaine, adresse: str) -> List[LigneHistorique]:
        lignes: List[LigneHistorique] = []
        solde = 0
        for bloc in list(chaine)[1:]:
            for tx in bloc.transactions:
                if adresse not in (tx.expediteur, tx.destinataire):
                    continue
                entrant = tx.destinataire == adresse
                solde += tx.montant if entrant else -tx.montant
                lignes.append(LigneHistorique(
                    index_bloc=bloc.index,
                    horodatage=bloc.horodatage,
                    montant=tx.montant,
                    entrant=entrant,
                    contrepartie=tx.expediteur if entrant else tx.destinataire,
                    id_transaction=tx.id,
                    solde_cumule=solde,
                ))
        return lignes
