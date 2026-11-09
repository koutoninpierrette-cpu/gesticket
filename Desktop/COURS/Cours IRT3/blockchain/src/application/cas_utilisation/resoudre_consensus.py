from __future__ import annotations

from typing import Optional

from application.ports.diffuseur import IDiffuseur
from domaine.entites.chaine import Chaine
from domaine.entites.noeud import Noeud
from domaine.services.validateur_chaine import ValidateurChaine


class ResoudreConsensus:
    """Consensus : adopter la chaîne VALIDE la plus longue parmi les pairs en ligne."""

    def __init__(self, validateur_chaine: ValidateurChaine, diffuseur: IDiffuseur):
        self._validateur_chaine = validateur_chaine
        self._diffuseur = diffuseur

    def executer(self, noeud: Noeud) -> bool:
        longueur_max = len(noeud.chaine) if self._validateur_chaine.valider(noeud.chaine).ok else 0
        meilleure: Optional[Chaine] = None
        for pair in self._diffuseur.pairs_de(noeud.nom):
            if (pair.en_ligne and len(pair.chaine) > longueur_max
                    and self._validateur_chaine.valider(pair.chaine).ok):
                meilleure, longueur_max = pair.chaine, len(pair.chaine)
        if meilleure is None:
            return False
        noeud.adopter_chaine(meilleure.copie())
        return True
