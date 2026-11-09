from __future__ import annotations

import time
from typing import Callable, Iterable

from application.cas_utilisation.consulter_chaine import ConsulterChaine
from application.service_noeud import ServiceNoeud
from domaine.entites.chaine import Chaine
from domaine.resultat import Resultat
from presentation.annuaire import Annuaire
from presentation.formatage import court


class PresentateurConsole:
    """Mise en forme texte : aucune règle métier ici, uniquement de l'affichage."""

    def __init__(self, consultation: ConsulterChaine, annuaire: Annuaire,
                 sortie: Callable[[str], None] = print):
        self._consultation = consultation
        self._annuaire = annuaire
        self._sortie = sortie

    def ligne(self, texte: str = "") -> None:
        self._sortie(texte)

    def titre(self, texte: str) -> None:
        self._sortie("\n" + "═" * 76)
        self._sortie(f" {texte}")
        self._sortie("═" * 76)

    def essai(self, description: str, resultat: Resultat) -> None:
        self._sortie(f"  {'✓ acceptée ' if resultat.ok else '✗ REJETÉE  '} {description}")
        self._sortie(f"               → {resultat.raison}")

    def etat_reseau(self, noeuds: Iterable[ServiceNoeud]) -> None:
        noeuds = list(noeuds)
        for n in noeuds:
            valide = self._consultation.valider(n.chaine).ok
            statut = "en ligne" if n.en_ligne else "HORS LIGNE"
            self._sortie(
                f"  {n.nom} | hauteur {n.chaine.hauteur:<2} | tête {court(n.chaine.tete.hash, 12):<13} "
                f"| mempool {n.taille_mempool} | {'chaîne valide  ' if valide else 'CHAÎNE CORROMPUE'} "
                f"| {statut}")
        en_ligne = [n for n in noeuds if n.en_ligne]
        tetes = {n.chaine.tete.hash for n in en_ligne}
        if any(not self._consultation.valider(n.chaine).ok for n in en_ligne):
            self._sortie("  → ⚠ un nœud en ligne détient une chaîne corrompue : "
                         "sa copie est rejetée par le réseau")
        elif len(tetes) == 1:
            self._sortie("  → ✓ consensus : tous les nœuds en ligne ont la même tête de chaîne")
        else:
            self._sortie("  → ✗ pas de consensus")

    def afficher_chaine(self, chaine: Chaine) -> None:
        nom = self._annuaire.nom
        for b in chaine:
            self._sortie(f"  ┌ Bloc {b.index} | hash {court(b.hash, 16)} "
                         f"| précédent {court(b.hash_precedent, 16)} | nonce {b.nonce}")
            for tx in b.transactions:
                self._sortie(f"  │   {nom(tx.expediteur):<8} → {nom(tx.destinataire):<8} "
                             f"{tx.montant:>5}   {tx.note}")
            self._sortie("  └" + "─" * 60)

    def afficher_soldes(self, chaine: Chaine, prefixe: str = "") -> None:
        nom = self._annuaire.nom
        soldes = sorted(self._consultation.soldes(chaine).items(), key=lambda x: nom(x[0]))
        self._sortie(f"  {prefixe}" + " | ".join(f"{nom(a)} : {s}" for a, s in soldes))

    def afficher_historique(self, chaine: Chaine, adresse: str) -> None:
        for l in self._consultation.historique(chaine, adresse):
            heure = time.strftime("%H:%M:%S", time.localtime(l.horodatage))
            signe = "+" if l.entrant else "-"
            sens = "de  " if l.entrant else "vers"
            self._sortie(f"  bloc {l.index_bloc} | {heure} | {signe}{l.montant:<3} "
                         f"| {sens} {self._annuaire.nom(l.contrepartie):<8} "
                         f"| tx {court(l.id_transaction, 8):<9} | solde cumulé : {l.solde_cumule}")
