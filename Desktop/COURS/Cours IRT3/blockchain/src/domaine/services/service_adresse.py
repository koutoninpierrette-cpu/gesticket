from domaine.ports.hacheur import IHacheur


class ServiceAdresse:
    """Une adresse est l'empreinte (tronquée) de la clé publique."""

    LONGUEUR = 40

    def __init__(self, hacheur: IHacheur):
        self._hacheur = hacheur

    def depuis_cle_publique(self, cle_publique: str) -> str:
        return self._hacheur.hacher(cle_publique)[:self.LONGUEUR]
