from dataclasses import dataclass


@dataclass(frozen=True)
class Resultat:
    """Objet-valeur : issue d'une vérification (succès / échec + raison)."""
    ok: bool
    raison: str = ""

    @classmethod
    def succes(cls, raison: str = "") -> "Resultat":
        return cls(True, raison)

    @classmethod
    def echec(cls, raison: str) -> "Resultat":
        return cls(False, raison)

    def __iter__(self):
        yield self.ok
        yield self.raison
