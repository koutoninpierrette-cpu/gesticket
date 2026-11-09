from __future__ import annotations

import secrets
from typing import Optional, Sequence, Tuple

from domaine.ports.service_signature import IServiceSignature
from infrastructure.crypto.courbe_secp256k1 import CourbeSecp256k1


class SignatureEcdsa(IServiceSignature):
    """ECDSA sur secp256k1. Clé publique encodée en hexadécimal (x ‖ y, 2 × 64 caractères)."""

    def __init__(self, courbe: Optional[CourbeSecp256k1] = None):
        self._c = courbe or CourbeSecp256k1()

    def generer_cle_privee(self) -> int:
        return secrets.randbelow(self._c.N - 1) + 1

    def cle_publique(self, cle_privee: int) -> str:
        x, y = self._c.multiplier(cle_privee, self._c.G)
        return f"{x:064x}{y:064x}"

    def signer(self, cle_privee: int, message_hex: str) -> Tuple[int, int]:
        n = self._c.N
        z = int(message_hex, 16) % n
        while True:
            k = secrets.randbelow(n - 1) + 1
            r = self._c.multiplier(k, self._c.G)[0] % n
            if r == 0:
                continue
            s = self._c.inverse(k, n) * (z + r * cle_privee) % n
            if s:
                return (r, s)

    def verifier(self, cle_publique: str, message_hex: str,
                 signature: Optional[Sequence[int]]) -> bool:
        try:
            r, s = signature
            pub = self._decoder(cle_publique)
            z = int(message_hex, 16)
        except (TypeError, ValueError):
            return False
        n = self._c.N
        if not (0 < r < n and 0 < s < n):
            return False
        w = self._c.inverse(s, n)
        pt = self._c.additionner(self._c.multiplier(z % n * w % n, self._c.G),
                                 self._c.multiplier(r * w % n, pub))
        return pt is not None and pt[0] % n == r

    def cle_publique_valide(self, cle_publique: str) -> bool:
        try:
            return self._c.contient(self._decoder(cle_publique))
        except (TypeError, ValueError):
            return False

    @staticmethod
    def _decoder(cle_publique: str) -> Tuple[int, int]:
        if len(cle_publique) != 128:
            raise ValueError("clé publique de longueur invalide")
        return int(cle_publique[:64], 16), int(cle_publique[64:], 16)
