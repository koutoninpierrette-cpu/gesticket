from dataclasses import dataclass, field


@dataclass(frozen=True)
class Portefeuille:
    """Paire de clés et adresse dérivée de la clé publique."""
    cle_privee: int = field(repr=False)
    cle_publique: str = ""
    adresse: str = ""
