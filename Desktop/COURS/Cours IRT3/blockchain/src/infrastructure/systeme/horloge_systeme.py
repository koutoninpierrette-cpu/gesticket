import time

from domaine.ports.horloge import IHorloge


class HorlogeSysteme(IHorloge):
    def maintenant(self) -> float:
        return time.time()
