from __future__ import annotations

import time
from typing import Callable, List, Sequence, Tuple

from application.cas_utilisation.consulter_chaine import ConsulterChaine
from application.cas_utilisation.creer_portefeuille import CreerPortefeuille
from application.cas_utilisation.creer_transaction import CreerTransaction
from application.service_noeud import ServiceNoeud
from domaine.entites.portefeuille import Portefeuille
from domaine.parametres import Parametres
from domaine.services.fabrique_bloc import FabriqueBloc
from domaine.services.preuve_de_travail import PreuveDeTravail
from presentation.annuaire import Annuaire
from presentation.formatage import court
from presentation.presentateur_console import PresentateurConsole

FabriqueReseau = Callable[[Sequence[Tuple[str, Portefeuille]]], List[ServiceNoeud]]


class ScenarioDemonstration:
    """Démontre immuabilité, traçabilité, sécurité et décentralisation."""

    def __init__(self, parametres: Parametres, creer_portefeuille: CreerPortefeuille,
                 creer_transaction: CreerTransaction, creer_reseau: FabriqueReseau,
                 consultation: ConsulterChaine, fabrique_bloc: FabriqueBloc,
                 preuve: PreuveDeTravail, annuaire: Annuaire, ecran: PresentateurConsole):
        self._p = parametres
        self._creer_portefeuille = creer_portefeuille
        self._tx = creer_transaction
        self._creer_reseau = creer_reseau
        self._consultation = consultation
        self._fabrique_bloc = fabrique_bloc
        self._preuve = preuve
        self._annuaire = annuaire
        self._ecran = ecran

    def executer(self) -> None:
        e, tx, cible = self._ecran, self._tx.executer, self._p.cible

        e.titre("1. BLOC 0 (génèse) : le point de départ commun de la chaîne")
        g = self._fabrique_bloc.genese()
        e.ligne("  Le bloc 0 n'a pas de bloc précédent (hash précédent = « 0 ») et ne contient")
        e.ligne("  aucune vraie transaction : seulement un message fondateur, miné comme les autres.")
        e.afficher_chaine([g])
        e.ligne(f"  hash complet      : {g.hash}")
        e.ligne(f"  preuve de travail : nonce {g.nonce} → le hash commence par {cible}")
        e.ligne("  Tous les nœuds démarrent avec exactement ce bloc : c'est la référence commune.")

        e.titre("2. DÉCENTRALISATION : création d'un réseau de 3 nœuds indépendants")
        pa, pb, pc, pm = (self._creer_portefeuille.executer() for _ in range(4))
        for p, nom in ((pa, "Alice"), (pb, "Bob"), (pc, "Charlie"), (pm, "Mallory")):
            self._annuaire.enregistrer(p.adresse, nom)
        noeuds = self._creer_reseau([("Nœud-A", pa), ("Nœud-B", pb), ("Nœud-C", pc)])
        A, B, C = noeuds
        for n in noeuds:
            e.ligne(f"  {n.nom} (opéré par {self._annuaire.nom(n.portefeuille.adresse)}) "
                    f"adresse {court(n.portefeuille.adresse, 16)}")
        e.ligne("  Chaque nœud possède SA PROPRE copie de la chaîne (à partir du bloc 0) "
                "et se synchronise avec ses pairs.")
        e.etat_reseau(noeuds)

        e.titre("3. Alice mine le bloc 1 (preuve de travail) et le réseau le propage")
        m = A.miner()
        e.ligne(f"  Bloc 1 miné en {m.duree:.2f}s | nonce {m.bloc.nonce} | hash {m.bloc.hash}")
        e.ligne(f"  (difficulté {self._p.difficulte} : le hash doit commencer par {cible})")
        e.etat_reseau(noeuds)

        e.titre("4. Transactions signées : Alice paie Bob et Charlie, puis Bob mine le bloc 2")
        e.essai("Alice → Bob 20 (soumise au nœud A)",
                A.soumettre_transaction(tx(pa, pb.adresse, 20, "loyer")))
        e.essai("Alice → Charlie 10 (soumise au nœud A)",
                A.soumettre_transaction(tx(pa, pc.adresse, 10, "cadeau")))
        e.ligne("  Propagation (gossip) : les transactions en attente sont déjà chez tous les nœuds :")
        e.etat_reseau(noeuds)
        m = B.miner()
        e.ligne(f"  Bob mine le bloc 2 en {m.duree:.2f}s "
                f"({len(m.bloc.transactions)} transactions dont la récompense)")
        e.afficher_soldes(A.chaine)

        e.titre("5. Bob paie Charlie 5, Charlie mine le bloc 3")
        e.essai("Bob → Charlie 5", B.soumettre_transaction(tx(pb, pc.adresse, 5, "remboursement")))
        m = C.miner()
        e.ligne(f"  Charlie mine le bloc 3 en {m.duree:.2f}s")
        e.afficher_soldes(A.chaine)

        e.titre("6. SÉCURITÉ : attaques tentées par Mallory, rejetées par le réseau")
        faux = tx(pm, pm.adresse, 30, "vol", expediteur=pa.adresse)
        e.essai("Usurpation : Mallory prétend dépenser l'argent d'Alice", A.soumettre_transaction(faux))
        modifiee = tx(pa, pb.adresse, 5, "café").copie()
        modifiee.montant = 25
        e.essai("Altération : montant changé de 5 à 25 après la signature d'Alice",
                A.soumettre_transaction(modifiee))
        e.essai("Double dépense : Bob tente d'envoyer 1000 alors qu'il en a moins",
                B.soumettre_transaction(tx(pb, pc.adresse, 1000, "trop")))
        rejeu = A.chaine[2].transactions[1].copie()
        e.essai("Rejeu : renvoi d'une ancienne transaction valide (Alice → Bob 20)",
                A.soumettre_transaction(rejeu))

        e.titre("7. TRAÇABILITÉ : historique complet et vérifiable du compte de Charlie")
        e.afficher_historique(A.chaine, pc.adresse)
        e.ligne("\n  Explorateur de blocs (copie du nœud A) :")
        e.afficher_chaine(A.chaine)

        e.titre("8. IMMUABILITÉ : falsifier le passé est détecté")
        e.ligne("  L'opérateur du nœud C modifie SA copie du bloc 2 : Alice → Bob passe de 20 à 2000.")
        C.chaine[2].transactions[1].montant = 2000
        self._afficher_validation("C", C)
        e.ligne("\n  Il recalcule alors la preuve de travail du bloc 2 pour « réparer » son hash…")
        debut = time.time()
        self._preuve.miner(C.chaine[2])
        e.ligne(f"  Nouveau hash du bloc 2 : {court(C.chaine[2].hash, 16)} "
                f"(re-miné en {time.time() - debut:.2f}s)")
        e.ligne(f"  Le bloc 3 pointe toujours vers le bloc 2 ? "
                f"{C.chaine[3].hash_precedent == C.chaine[2].hash}"
                "  ← la chaîne est rompue, il faudrait re-miner TOUS les blocs suivants")
        self._afficher_validation("C", C)
        e.ligne("  Et la signature d'Alice interdit de toute façon de changer le montant.")

        e.titre("9. DÉCENTRALISATION : le réseau rejette la copie falsifiée et reste disponible")
        e.etat_reseau(noeuds)
        A.soumettre_transaction(tx(pa, pb.adresse, 3, "remboursement"))
        A.miner()
        e.ligne("\n  A mine le bloc 4. C reçoit le bloc, constate que SA chaîne est invalide")
        e.ligne("  et adopte la chaîne valide la plus longue du réseau :")
        e.etat_reseau(noeuds)

        e.ligne("\n  Panne : le nœud B se déconnecte, le réseau continue sans lui.")
        B.mettre_hors_ligne()
        A.soumettre_transaction(tx(pa, pc.adresse, 2, "déjeuner"))
        C.miner()
        e.etat_reseau(noeuds)
        e.ligne("\n  B revient en ligne et se resynchronise avec ses pairs :")
        B.remettre_en_ligne()
        B.resoudre()
        e.etat_reseau(noeuds)

        e.titre("10. Bilan : soldes vus par chaque nœud (identiques partout)")
        for n in noeuds:
            e.afficher_soldes(n.chaine, prefixe=f"{n.nom} : ")

    def _afficher_validation(self, nom: str, noeud: ServiceNoeud) -> None:
        ok, raison = self._consultation.valider(noeud.chaine)
        self._ecran.ligne(f"  Validation de la chaîne de {nom} : {'✓' if ok else '✗'} {raison}")
