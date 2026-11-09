#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mini-blockchain pédagogique en Python pur (aucune dépendance externe, Python 3.8+).

Quatre propriétés démontrées :
  1. Immuabilité      : blocs chaînés par SHA-256 + preuve de travail
  2. Traçabilité      : historique complet et vérifiable de chaque adresse
  3. Sécurité         : signatures ECDSA (secp256k1), anti-rejeu, anti-double-dépense
  4. Décentralisation : plusieurs nœuds, propagation (gossip), consensus
                        « chaîne valide la plus longue »

Projet éducatif : ne pas utiliser pour protéger de vrais fonds.
"""
import copy
import hashlib
import json
import secrets
import time

DIFFICULTE = 4          # nombre de zéros hexadécimaux exigés au début du hash
RECOMPENSE = 50         # récompense de minage
RESEAU = "RESEAU"       # émetteur fictif des récompenses
NOMS = {RESEAU: "Réseau", "GENESE": "Génèse"}


# ──────────────────────────── Utilitaires ────────────────────────────
def sha256(texte):
    return hashlib.sha256(texte.encode()).hexdigest()


def court(h, n=10):
    return h if len(h) <= n else h[:n] + "…"


def nom(adresse):
    return NOMS.get(adresse, court(adresse, 8))


# ───────────── Cryptographie : ECDSA sur la courbe secp256k1 ─────────────
P = 2**256 - 2**32 - 977
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)


def _inv(a, m):
    return pow(a, -1, m)


def _add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if p1 == p2:
        lam = 3 * x1 * x1 * _inv(2 * y1, P) % P
    else:
        lam = (y2 - y1) * _inv(x2 - x1, P) % P
    x3 = (lam * lam - x1 - x2) % P
    return (x3, (lam * (x1 - x3) - y1) % P)


def _mul(k, pt):
    r = None
    while k:
        if k & 1:
            r = _add(r, pt)
        pt = _add(pt, pt)
        k >>= 1
    return r


def ecdsa_sign(cle_privee, hash_hex):
    z = int(hash_hex, 16) % N
    while True:
        k = secrets.randbelow(N - 1) + 1
        r = _mul(k, G)[0] % N
        if r == 0:
            continue
        s = _inv(k, N) * (z + r * cle_privee) % N
        if s:
            return [r, s]


def ecdsa_verify(cle_publique, hash_hex, signature):
    r, s = signature
    if not (0 < r < N and 0 < s < N):
        return False
    z = int(hash_hex, 16) % N
    w = _inv(s, N)
    pt = _add(_mul(z * w % N, G), _mul(r * w % N, cle_publique))
    return pt is not None and pt[0] % N == r


# ──────────────────────────── Portefeuille ────────────────────────────
class Portefeuille:
    def __init__(self):
        self.prive = secrets.randbelow(N - 1) + 1
        pub = _mul(self.prive, G)
        self.cle_publique = f"{pub[0]:064x}{pub[1]:064x}"
        self.adresse = sha256(self.cle_publique)[:40]   # adresse = empreinte de la clé publique

    def creer_tx(self, destinataire, montant, note="", expediteur=None):
        tx = {
            "expediteur": expediteur or self.adresse,
            "cle_publique": self.cle_publique,
            "destinataire": destinataire,
            "montant": montant,
            "horodatage": round(time.time(), 3),
            "note": note,
            "nonce": secrets.token_hex(4),
        }
        tx["id"] = id_tx(tx)
        tx["signature"] = ecdsa_sign(self.prive, tx["id"])
        return tx


# ──────────────────────────── Transactions ────────────────────────────
def id_tx(tx):
    corps = {k: v for k, v in tx.items() if k not in ("id", "signature")}
    return sha256(json.dumps(corps, sort_keys=True))


def tx_recompense(destinataire, index):
    tx = {
        "expediteur": RESEAU,
        "cle_publique": "",
        "destinataire": destinataire,
        "montant": RECOMPENSE,
        "horodatage": round(time.time(), 3),
        "note": f"récompense du bloc {index}",
    }
    tx["id"] = id_tx(tx)
    tx["signature"] = None
    return tx


def verifier_signature(tx):
    try:
        if tx["id"] != id_tx(tx):
            return False, "contenu modifié après signature"
        if not isinstance(tx["montant"], int) or tx["montant"] <= 0:
            return False, "montant invalide"
        cle = tx["cle_publique"]
        pub = (int(cle[:64], 16), int(cle[64:], 16))
        if (pub[1] ** 2 - pub[0] ** 3 - 7) % P != 0:
            return False, "clé publique hors de la courbe"
        if sha256(cle)[:40] != tx["expediteur"]:
            return False, "la clé publique ne correspond pas à l'adresse de l'expéditeur"
        if not ecdsa_verify(pub, tx["id"], tx["signature"]):
            return False, "signature invalide"
        return True, ""
    except (KeyError, ValueError, TypeError):
        return False, "transaction mal formée"


def racine_merkle(txs):
    niveau = [id_tx(t) for t in txs] or [sha256("")]
    while len(niveau) > 1:
        if len(niveau) % 2:
            niveau.append(niveau[-1])
        niveau = [sha256(niveau[i] + niveau[i + 1]) for i in range(0, len(niveau), 2)]
    return niveau[0]


# ──────────────────────────── Blocs et chaîne ────────────────────────────
class Bloc:
    def __init__(self, index, horodatage, transactions, hash_precedent, mineur=""):
        self.index = index
        self.horodatage = horodatage
        self.transactions = transactions
        self.hash_precedent = hash_precedent
        self.mineur = mineur
        self.nonce = 0
        self.hash = self.calculer_hash()

    def calculer_hash(self, racine=None):
        racine = racine or racine_merkle(self.transactions)
        entete = json.dumps([self.index, self.horodatage, racine,
                             self.hash_precedent, self.mineur, self.nonce])
        return sha256(entete)

    def miner(self):
        """Preuve de travail : chercher un nonce dont le hash commence par N zéros."""
        racine = racine_merkle(self.transactions)
        cible = "0" * DIFFICULTE
        self.nonce = 0
        while True:
            h = self.calculer_hash(racine)
            if h.startswith(cible):
                self.hash = h
                return
            self.nonce += 1


_GENESE = None


def genese():
    """Bloc 0 : point de départ commun à tous les nœuds (contenu fixe, donc hash identique)."""
    global _GENESE
    if _GENESE is None:
        tx = {
            "expediteur": RESEAU,
            "cle_publique": "",
            "destinataire": "GENESE",
            "montant": 0,
            "horodatage": 0,
            "note": "Bloc génèse : début de la chaîne",
        }
        tx["id"] = id_tx(tx)
        tx["signature"] = None
        bloc = Bloc(0, 0, [tx], "0", "")
        bloc.miner()
        _GENESE = bloc
    return copy.deepcopy(_GENESE)


def appliquer_bloc(bloc, soldes, vus):
    """Vérifie les transactions d'un bloc et met à jour les soldes."""
    if not bloc.transactions or bloc.transactions[0]["expediteur"] != RESEAU:
        return False, "transaction de récompense manquante"
    cb = bloc.transactions[0]
    if cb["montant"] != RECOMPENSE or cb["destinataire"] != bloc.mineur or cb["id"] != id_tx(cb):
        return False, "récompense invalide"
    soldes[cb["destinataire"]] = soldes.get(cb["destinataire"], 0) + cb["montant"]
    vus.add(cb["id"])
    for tx in bloc.transactions[1:]:
        if tx["expediteur"] == RESEAU:
            return False, "récompense en double"
        ok, raison = verifier_signature(tx)
        if not ok:
            return False, f"transaction {court(tx.get('id', '?'), 8)} : {raison}"
        if tx["id"] in vus:
            return False, "transaction rejouée"
        if soldes.get(tx["expediteur"], 0) < tx["montant"]:
            return False, "solde insuffisant"
        soldes[tx["expediteur"]] -= tx["montant"]
        soldes[tx["destinataire"]] = soldes.get(tx["destinataire"], 0) + tx["montant"]
        vus.add(tx["id"])
    return True, ""


def valider_chaine(chaine):
    if not chaine or chaine[0].hash != genese().hash or chaine[0].calculer_hash() != chaine[0].hash:
        return False, "bloc génèse invalide"
    soldes, vus = {}, set()
    for i in range(1, len(chaine)):
        b, prec = chaine[i], chaine[i - 1]
        if b.index != i:
            return False, f"Bloc {i} : index incohérent"
        if b.hash_precedent != prec.hash:
            return False, f"Bloc {i} : chaînage rompu (hash précédent ≠ hash du bloc {i - 1})"
        if b.calculer_hash() != b.hash:
            return False, f"Bloc {i} : hash invalide, le contenu a été modifié"
        if not b.hash.startswith("0" * DIFFICULTE):
            return False, f"Bloc {i} : preuve de travail insuffisante"
        ok, raison = appliquer_bloc(b, soldes, vus)
        if not ok:
            return False, f"Bloc {i} : {raison}"
    return True, "chaîne valide"


def calculer_soldes(chaine):
    soldes, vus = {}, set()
    for b in chaine[1:]:
        appliquer_bloc(b, soldes, vus)
    return soldes, vus


# ──────────────────────────── Nœud du réseau ────────────────────────────
class Noeud:
    def __init__(self, nom_noeud, portefeuille):
        self.nom = nom_noeud
        self.portefeuille = portefeuille
        self.chaine = [genese()]
        self.mempool = {}
        self.pairs = []
        self.en_ligne = True

    def soumettre_tx(self, tx):
        """Valide une transaction, la garde en attente et la propage aux pairs."""
        if not self.en_ligne:
            return False, "nœud hors ligne"
        if tx.get("id") in self.mempool:
            return True, "déjà connue"
        ok, raison = verifier_signature(tx)
        if not ok:
            return False, raison
        soldes, vus = calculer_soldes(self.chaine)
        if tx["id"] in vus:
            return False, "transaction déjà enregistrée dans la chaîne (tentative de rejeu)"
        en_attente = sum(t["montant"] for t in self.mempool.values()
                         if t["expediteur"] == tx["expediteur"])
        if soldes.get(tx["expediteur"], 0) - en_attente < tx["montant"]:
            return False, "solde insuffisant"
        self.mempool[tx["id"]] = copy.deepcopy(tx)
        for p in self.pairs:
            p.soumettre_tx(tx)
        return True, "acceptée et propagée"

    def _nettoyer_mempool(self, bloc):
        for tx in bloc.transactions:
            self.mempool.pop(tx["id"], None)

    def miner(self):
        soldes, _ = calculer_soldes(self.chaine)
        choisies, depense = [], {}
        for tx in sorted(self.mempool.values(), key=lambda t: t["horodatage"]):
            d = depense.get(tx["expediteur"], 0)
            if soldes.get(tx["expediteur"], 0) - d >= tx["montant"]:
                choisies.append(copy.deepcopy(tx))
                depense[tx["expediteur"]] = d + tx["montant"]
        index = len(self.chaine)
        adresse = self.portefeuille.adresse
        bloc = Bloc(index, round(time.time(), 3),
                    [tx_recompense(adresse, index)] + choisies,
                    self.chaine[-1].hash, adresse)
        debut = time.time()
        bloc.miner()
        duree = time.time() - debut
        self.chaine.append(bloc)
        self._nettoyer_mempool(bloc)
        for p in self.pairs:
            p.recevoir_bloc(bloc)
        return bloc, duree

    def recevoir_bloc(self, bloc):
        if not self.en_ligne:
            return
        if any(b.hash == bloc.hash for b in self.chaine):
            return
        tete = self.chaine[-1]
        if bloc.index == len(self.chaine) and bloc.hash_precedent == tete.hash:
            ok, _ = valider_chaine(self.chaine + [bloc])
            if ok:
                self.chaine.append(copy.deepcopy(bloc))
                self._nettoyer_mempool(bloc)
                for p in self.pairs:
                    p.recevoir_bloc(bloc)
                return
        self.resoudre()     # fork, retard ou chaîne locale corrompue

    def resoudre(self):
        """Consensus : adopter la chaîne VALIDE la plus longue du réseau."""
        ok, _ = valider_chaine(self.chaine)
        meilleure_long = len(self.chaine) if ok else 0
        meilleure = None
        for p in self.pairs:
            if p.en_ligne and len(p.chaine) > meilleure_long and valider_chaine(p.chaine)[0]:
                meilleure, meilleure_long = p.chaine, len(p.chaine)
        if meilleure:
            self.chaine = copy.deepcopy(meilleure)
            for b in self.chaine:
                self._nettoyer_mempool(b)
            return True
        return False


# ──────────────────────────── Affichage ────────────────────────────
def titre(texte):
    print("\n" + "═" * 76)
    print(f" {texte}")
    print("═" * 76)


def essai(description, resultat):
    ok, raison = resultat
    print(f"  {'✓ acceptée ' if ok else '✗ REJETÉE  '} {description}")
    print(f"               → {raison}")


def etat_reseau(noeuds):
    for n in noeuds:
        ok, _ = valider_chaine(n.chaine)
        statut = "en ligne" if n.en_ligne else "HORS LIGNE"
        print(f"  {n.nom} | hauteur {len(n.chaine) - 1:<2} | tête {court(n.chaine[-1].hash, 12):<13} "
              f"| mempool {len(n.mempool)} | {'chaîne valide  ' if ok else 'CHAÎNE CORROMPUE'} | {statut}")
    en_ligne = [n for n in noeuds if n.en_ligne]
    tetes = {n.chaine[-1].hash for n in en_ligne}
    if any(not valider_chaine(n.chaine)[0] for n in en_ligne):
        print("  → ⚠ un nœud en ligne détient une chaîne corrompue : sa copie est rejetée par le réseau")
    elif len(tetes) == 1:
        print("  → ✓ consensus : tous les nœuds en ligne ont la même tête de chaîne")
    else:
        print("  → ✗ pas de consensus")


def afficher_chaine(chaine):
    for b in chaine:
        print(f"  ┌ Bloc {b.index} | hash {court(b.hash, 16)} | précédent {court(b.hash_precedent, 16)} "
              f"| nonce {b.nonce}")
        for tx in b.transactions:
            print(f"  │   {nom(tx['expediteur']):<8} → {nom(tx['destinataire']):<8} "
                  f"{tx['montant']:>5}   {tx.get('note', '')}")
        print("  └" + "─" * 60)


def afficher_soldes(chaine):
    soldes, _ = calculer_soldes(chaine)
    print("  " + " | ".join(f"{nom(a)} : {s}" for a, s in sorted(soldes.items(), key=lambda x: nom(x[0]))))


def afficher_historique(chaine, adresse):
    solde = 0
    for b in chaine[1:]:
        for tx in b.transactions:
            if adresse not in (tx["expediteur"], tx["destinataire"]):
                continue
            entrant = tx["destinataire"] == adresse
            solde += tx["montant"] if entrant else -tx["montant"]
            autre = tx["expediteur"] if entrant else tx["destinataire"]
            heure = time.strftime("%H:%M:%S", time.localtime(b.horodatage))
            print(f"  bloc {b.index} | {heure} | {'+' if entrant else '-'}{tx['montant']:<3} "
                  f"| {'de  ' if entrant else 'vers'} {nom(autre):<8} | tx {court(tx['id'], 8):<9} "
                  f"| solde cumulé : {solde}")


# ──────────────────────────── Démonstration ────────────────────────────
def main():
    titre("1. BLOC 0 (génèse) : le point de départ commun de la chaîne")
    g = genese()
    print("  Le bloc 0 n'a pas de bloc précédent (hash précédent = « 0 ») et ne contient")
    print("  aucune vraie transaction : seulement un message fondateur, miné comme les autres.")
    afficher_chaine([g])
    print(f"  hash complet      : {g.hash}")
    print(f"  preuve de travail : nonce {g.nonce} → le hash commence par {'0' * DIFFICULTE}")
    print("  Tous les nœuds démarrent avec exactement ce bloc : c'est la référence commune.")

    titre("2. DÉCENTRALISATION : création d'un réseau de 3 nœuds indépendants")
    pa, pb, pc, pm = Portefeuille(), Portefeuille(), Portefeuille(), Portefeuille()
    NOMS.update({pa.adresse: "Alice", pb.adresse: "Bob", pc.adresse: "Charlie", pm.adresse: "Mallory"})
    A, B, C = Noeud("Nœud-A", pa), Noeud("Nœud-B", pb), Noeud("Nœud-C", pc)
    noeuds = [A, B, C]
    for n in noeuds:
        n.pairs = [x for x in noeuds if x is not n]
        print(f"  {n.nom} (opéré par {nom(n.portefeuille.adresse)}) adresse {court(n.portefeuille.adresse, 16)}")
    print("  Chaque nœud possède SA PROPRE copie de la chaîne (à partir du bloc 0) et se synchronise avec ses pairs.")
    etat_reseau(noeuds)

    titre("3. Alice mine le bloc 1 (preuve de travail) et le réseau le propage")
    bloc, d = A.miner()
    print(f"  Bloc 1 miné en {d:.2f}s | nonce {bloc.nonce} | hash {bloc.hash}")
    print(f"  (difficulté {DIFFICULTE} : le hash doit commencer par {'0' * DIFFICULTE})")
    etat_reseau(noeuds)

    titre("4. Transactions signées : Alice paie Bob et Charlie, puis Bob mine le bloc 2")
    t1 = pa.creer_tx(pb.adresse, 20, "loyer")
    t2 = pa.creer_tx(pc.adresse, 10, "cadeau")
    essai("Alice → Bob 20 (soumise au nœud A)", A.soumettre_tx(t1))
    essai("Alice → Charlie 10 (soumise au nœud A)", A.soumettre_tx(t2))
    print("  Propagation (gossip) : les transactions en attente sont déjà chez tous les nœuds :")
    etat_reseau(noeuds)
    bloc, d = B.miner()
    print(f"  Bob mine le bloc 2 en {d:.2f}s ({len(bloc.transactions)} transactions dont la récompense)")
    afficher_soldes(A.chaine)

    titre("5. Bob paie Charlie 5, Charlie mine le bloc 3")
    essai("Bob → Charlie 5", B.soumettre_tx(pb.creer_tx(pc.adresse, 5, "remboursement")))
    bloc, d = C.miner()
    print(f"  Charlie mine le bloc 3 en {d:.2f}s")
    afficher_soldes(A.chaine)

    titre("6. SÉCURITÉ : attaques tentées par Mallory, rejetées par le réseau")
    faux = pm.creer_tx(pm.adresse, 30, "vol", expediteur=pa.adresse)
    essai("Usurpation : Mallory prétend dépenser l'argent d'Alice", A.soumettre_tx(faux))
    legit = pa.creer_tx(pb.adresse, 5, "café")
    modifiee = copy.deepcopy(legit)
    modifiee["montant"] = 25
    essai("Altération : montant changé de 5 à 25 après la signature d'Alice", A.soumettre_tx(modifiee))
    essai("Double dépense : Bob tente d'envoyer 1000 alors qu'il en a moins",
          B.soumettre_tx(pb.creer_tx(pc.adresse, 1000, "trop")))
    rejeu = copy.deepcopy(A.chaine[2].transactions[1])
    essai("Rejeu : renvoi d'une ancienne transaction valide (Alice → Bob 20)", A.soumettre_tx(rejeu))

    titre("7. TRAÇABILITÉ : historique complet et vérifiable du compte de Charlie")
    afficher_historique(A.chaine, pc.adresse)
    print("\n  Explorateur de blocs (copie du nœud A) :")
    afficher_chaine(A.chaine)

    titre("8. IMMUABILITÉ : falsifier le passé est détecté")
    print("  L'opérateur du nœud C modifie SA copie du bloc 2 : Alice → Bob passe de 20 à 2000.")
    C.chaine[2].transactions[1]["montant"] = 2000
    ok, raison = valider_chaine(C.chaine)
    print(f"  Validation de la chaîne de C : {'✓' if ok else '✗'} {raison}")
    print("\n  Il recalcule alors la preuve de travail du bloc 2 pour « réparer » son hash…")
    debut = time.time()
    C.chaine[2].miner()
    print(f"  Nouveau hash du bloc 2 : {court(C.chaine[2].hash, 16)} (re-miné en {time.time() - debut:.2f}s)")
    print(f"  Le bloc 3 pointe toujours vers le bloc 2 ? {C.chaine[3].hash_precedent == C.chaine[2].hash}"
          "  ← la chaîne est rompue, il faudrait re-miner TOUS les blocs suivants")
    ok, raison = valider_chaine(C.chaine)
    print(f"  Validation de la chaîne de C : {'✓' if ok else '✗'} {raison}")
    print("  Et la signature d'Alice interdit de toute façon de changer le montant.")

    titre("9. DÉCENTRALISATION : le réseau rejette la copie falsifiée et reste disponible")
    etat_reseau(noeuds)
    A.soumettre_tx(pa.creer_tx(pb.adresse, 3, "remboursement"))
    bloc, d = A.miner()
    print(f"\n  A mine le bloc 4. C reçoit le bloc, constate que SA chaîne est invalide")
    print("  et adopte la chaîne valide la plus longue du réseau :")
    etat_reseau(noeuds)

    print("\n  Panne : le nœud B se déconnecte, le réseau continue sans lui.")
    B.en_ligne = False
    A.soumettre_tx(pa.creer_tx(pc.adresse, 2, "déjeuner"))
    C.miner()
    etat_reseau(noeuds)
    print("\n  B revient en ligne et se resynchronise avec ses pairs :")
    B.en_ligne = True
    B.resoudre()
    etat_reseau(noeuds)

    titre("10. Bilan : soldes vus par chaque nœud (identiques partout)")
    for n in noeuds:
        print(f"  {n.nom} :", end=" ")
        afficher_soldes(n.chaine)


if __name__ == "__main__":
    main()