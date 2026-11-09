from __future__ import annotations

from typing import Dict

from domaine.parametres import Parametres
from presentation.formatage import court


class Annuaire:
    """Associe des noms lisibles aux adresses (purement cosmétique)."""

    def __init__(self, parametres: Parametres):
        self._noms: Dict[str, str] = {
            parametres.emetteur_reseau: "Réseau",
            parametres.destinataire_genese: "Génèse",
        }

    def enregistrer(self, adresse: str, nom: str) -> None:
        self._noms[adresse] = nom

    def nom(self, adresse: str) -> str:
        return self._noms.get(adresse, court(adresse, 8))
