from __future__ import annotations

from typing import Optional, Tuple

Point = Optional[Tuple[int, int]]       # None = point à l'infini


class CourbeSecp256k1:
    """Arithmétique sur la courbe elliptique y² = x³ + 7 (mod P), utilisée par Bitcoin."""

    P = 2**256 - 2**32 - 977
    N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
    G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
         0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

    @staticmethod
    def inverse(a: int, m: int) -> int:
        return pow(a, -1, m)

    def additionner(self, p1: Point, p2: Point) -> Point:
        if p1 is None:
            return p2
        if p2 is None:
            return p1
        x1, y1 = p1
        x2, y2 = p2
        if x1 == x2 and (y1 + y2) % self.P == 0:
            return None
        if p1 == p2:
            lam = 3 * x1 * x1 * self.inverse(2 * y1, self.P) % self.P
        else:
            lam = (y2 - y1) * self.inverse(x2 - x1, self.P) % self.P
        x3 = (lam * lam - x1 - x2) % self.P
        return (x3, (lam * (x1 - x3) - y1) % self.P)

    def multiplier(self, k: int, point: Point) -> Point:
        resultat: Point = None
        while k:
            if k & 1:
                resultat = self.additionner(resultat, point)
            point = self.additionner(point, point)
            k >>= 1
        return resultat

    def contient(self, point: Tuple[int, int]) -> bool:
        x, y = point
        return (y * y - x ** 3 - 7) % self.P == 0
