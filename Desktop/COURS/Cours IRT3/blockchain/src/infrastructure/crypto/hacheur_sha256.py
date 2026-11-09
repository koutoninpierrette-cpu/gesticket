import hashlib

from domaine.ports.hacheur import IHacheur


class HacheurSha256(IHacheur):
    def hacher(self, texte: str) -> str:
        return hashlib.sha256(texte.encode()).hexdigest()
