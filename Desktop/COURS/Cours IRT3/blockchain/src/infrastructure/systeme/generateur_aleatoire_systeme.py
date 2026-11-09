import secrets

from domaine.ports.generateur_aleatoire import IGenerateurAleatoire


class GenerateurAleatoireSysteme(IGenerateurAleatoire):
    def jeton_hex(self, nb_octets: int) -> str:
        return secrets.token_hex(nb_octets)
