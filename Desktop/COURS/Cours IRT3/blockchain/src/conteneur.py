"""Racine de composition : le SEUL endroit qui connaît les classes concrètes.

Toutes les dépendances sont créées ici puis injectées par constructeur
(principe d'inversion des dépendances). Pour changer d'algorithme de hachage,
de signature ou de transport réseau, il suffit de modifier ce fichier.
"""
from __future__ import annotations

from typing import List, Optional, Sequence, Tuple

from application.cas_utilisation.consulter_chaine import ConsulterChaine
from application.cas_utilisation.creer_portefeuille import CreerPortefeuille
from application.cas_utilisation.creer_transaction import CreerTransaction
from application.cas_utilisation.miner_bloc import MinerBloc
from application.cas_utilisation.recevoir_bloc import RecevoirBloc
from application.cas_utilisation.resoudre_consensus import ResoudreConsensus
from application.cas_utilisation.soumettre_transaction import SoumettreTransaction
from application.service_noeud import ServiceNoeud
from domaine.entites.noeud import Noeud
from domaine.entites.portefeuille import Portefeuille
from domaine.parametres import Parametres
from domaine.services.applicateur_bloc import ApplicateurBloc
from domaine.services.arbre_merkle import ArbreMerkle
from domaine.services.calculateur_soldes import CalculateurSoldes
from domaine.services.fabrique_bloc import FabriqueBloc
from domaine.services.fabrique_transaction import FabriqueTransaction
from domaine.services.hacheur_bloc import HacheurBloc
from domaine.services.identifiant_transaction import IdentifiantTransaction
from domaine.services.preuve_de_travail import PreuveDeTravail
from domaine.services.selecteur_transactions import SelecteurTransactions
from domaine.services.service_adresse import ServiceAdresse
from domaine.services.validateur_chaine import ValidateurChaine
from domaine.services.validateur_transaction import ValidateurTransaction
from infrastructure.crypto.hacheur_sha256 import HacheurSha256
from infrastructure.crypto.signature_ecdsa import SignatureEcdsa
from infrastructure.reseau.reseau_en_memoire import ReseauEnMemoire
from infrastructure.systeme.generateur_aleatoire_systeme import GenerateurAleatoireSysteme
from infrastructure.systeme.horloge_systeme import HorlogeSysteme


class Conteneur:
    def __init__(self, parametres: Optional[Parametres] = None):
        p = self.parametres = parametres or Parametres()

        # ── Infrastructure (adaptateurs concrets des ports) ──
        self.hacheur = HacheurSha256()
        self.signature = SignatureEcdsa()
        self.horloge = HorlogeSysteme()
        self.aleatoire = GenerateurAleatoireSysteme()
        self.reseau = ReseauEnMemoire()

        # ── Domaine ──
        self.identifiant = IdentifiantTransaction(self.hacheur)
        self.adresses = ServiceAdresse(self.hacheur)
        self.merkle = ArbreMerkle(self.hacheur, self.identifiant)
        self.hacheur_bloc = HacheurBloc(self.hacheur, self.merkle)
        self.preuve_de_travail = PreuveDeTravail(self.hacheur_bloc, p)
        self.validateur_transaction = ValidateurTransaction(self.identifiant, self.signature,
                                                            self.adresses)
        self.fabrique_transaction = FabriqueTransaction(self.identifiant, self.horloge, p)
        self.fabrique_bloc = FabriqueBloc(self.hacheur_bloc, self.preuve_de_travail,
                                          self.fabrique_transaction)
        self.applicateur = ApplicateurBloc(self.validateur_transaction, self.identifiant, p)
        self.calculateur_soldes = CalculateurSoldes(self.applicateur)
        self.validateur_chaine = ValidateurChaine(self.fabrique_bloc, self.hacheur_bloc,
                                                  self.preuve_de_travail, self.applicateur)
        self.selecteur = SelecteurTransactions()

        # ── Application (cas d'utilisation sans état, partagés par tous les nœuds) ──
        self.creer_portefeuille = CreerPortefeuille(self.signature, self.adresses)
        self.creer_transaction = CreerTransaction(self.signature, self.identifiant,
                                                  self.horloge, self.aleatoire)
        self.consulter_chaine = ConsulterChaine(self.validateur_chaine, self.calculateur_soldes)
        self.soumettre_transaction = SoumettreTransaction(
            self.validateur_transaction, self.calculateur_soldes, self.reseau)
        self.miner_bloc = MinerBloc(
            self.calculateur_soldes, self.selecteur, self.fabrique_transaction,
            self.fabrique_bloc, self.preuve_de_travail, self.horloge, self.reseau)
        self.resoudre_consensus = ResoudreConsensus(self.validateur_chaine, self.reseau)
        self.recevoir_bloc = RecevoirBloc(self.validateur_chaine, self.resoudre_consensus,
                                          self.reseau)

    def creer_noeud(self, nom: str, portefeuille: Portefeuille) -> ServiceNoeud:
        noeud = Noeud(nom, portefeuille, self.fabrique_bloc.genese())
        service = ServiceNoeud(noeud, self.soumettre_transaction, self.miner_bloc,
                               self.recevoir_bloc, self.resoudre_consensus)
        self.reseau.rejoindre(service)
        return service

    def creer_reseau(self, definitions: Sequence[Tuple[str, Portefeuille]]) -> List[ServiceNoeud]:
        """Crée les nœuds puis les connecte tous entre eux (maillage complet)."""
        noeuds = [self.creer_noeud(nom, pf) for nom, pf in definitions]
        self.reseau.connecter_tous()
        return noeuds
