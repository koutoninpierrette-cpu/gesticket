from abc import ABC, abstractmethod
from typing import Optional, Sequence, Tuple


class IServiceSignature(ABC):
    """Schéma de signature asymétrique (clé privée → signe, clé publique → vérifie)."""

    @abstractmethod
    def generer_cle_privee(self) -> int: ...

    @abstractmethod
    def cle_publique(self, cle_privee: int) -> str: ...

    @abstractmethod
    def signer(self, cle_privee: int, message_hex: str) -> Tuple[int, int]: ...

    @abstractmethod
    def verifier(self, cle_publique: str, message_hex: str,
                 signature: Optional[Sequence[int]]) -> bool: ...

    @abstractmethod
    def cle_publique_valide(self, cle_publique: str) -> bool: ...
