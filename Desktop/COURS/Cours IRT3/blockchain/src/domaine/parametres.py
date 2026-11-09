from dataclasses import dataclass


@dataclass(frozen=True)
class Parametres:
    """Règles du protocole partagées par tous les nœuds."""
    difficulte: int = 4                 # nombre de zéros hexadécimaux exigés au début du hash
    recompense: int = 50                # récompense de minage
    emetteur_reseau: str = "RESEAU"     # émetteur fictif des récompenses
    destinataire_genese: str = "GENESE"

    @property
    def cible(self) -> str:
        return "0" * self.difficulte
