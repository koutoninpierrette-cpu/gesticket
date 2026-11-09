from domaine.entites.portefeuille import Portefeuille
from domaine.ports.service_signature import IServiceSignature
from domaine.services.service_adresse import ServiceAdresse


class CreerPortefeuille:
    def __init__(self, signature: IServiceSignature, adresses: ServiceAdresse):
        self._signature = signature
        self._adresses = adresses

    def executer(self) -> Portefeuille:
        prive = self._signature.generer_cle_privee()
        publique = self._signature.cle_publique(prive)
        return Portefeuille(prive, publique, self._adresses.depuis_cle_publique(publique))
