from dataclasses import dataclass


@dataclass(frozen=True)
class LigneHistorique:
    """Un mouvement sur un compte, tel qu'il apparaît dans la chaîne."""
    index_bloc: int
    horodatage: float
    montant: int
    entrant: bool
    contrepartie: str
    id_transaction: str
    solde_cumule: int
