import unittest

from conteneur import Conteneur
from domaine.parametres import Parametres


class BaseBlockchain(unittest.TestCase):
    """Réseau de 3 nœuds avec une difficulté faible pour des tests rapides."""

    def setUp(self):
        self.c = Conteneur(Parametres(difficulte=2))
        self.pa, self.pb, self.pc = (self.c.creer_portefeuille.executer() for _ in range(3))
        self.A, self.B, self.C = self.c.creer_reseau(
            [("A", self.pa), ("B", self.pb), ("C", self.pc)])
        self.A.miner()                      # Alice gagne 50

    def tx(self, portefeuille, destinataire, montant, **kw):
        return self.c.creer_transaction.executer(portefeuille, destinataire.adresse, montant, **kw)

    def soldes(self, noeud):
        return self.c.consulter_chaine.soldes(noeud.chaine)

    def valide(self, noeud):
        return self.c.consulter_chaine.valider(noeud.chaine).ok


class TestTransactions(BaseBlockchain):
    def test_transaction_propagee_et_minee(self):
        self.assertTrue(self.A.soumettre_transaction(self.tx(self.pa, self.pb, 20)).ok)
        self.assertEqual(self.C.taille_mempool, 1)          # gossip
        self.B.miner()
        for n in (self.A, self.B, self.C):
            self.assertEqual(self.soldes(n)[self.pb.adresse], 20 + 50)
            self.assertEqual(n.taille_mempool, 0)

    def test_usurpation_rejetee(self):
        faux = self.tx(self.pb, self.pb, 10, expediteur=self.pa.adresse)
        self.assertFalse(self.A.soumettre_transaction(faux).ok)

    def test_alteration_rejetee(self):
        t = self.tx(self.pa, self.pb, 5)
        t.montant = 25
        resultat = self.A.soumettre_transaction(t)
        self.assertFalse(resultat.ok)
        self.assertIn("modifié", resultat.raison)

    def test_double_depense_rejetee(self):
        self.assertTrue(self.A.soumettre_transaction(self.tx(self.pa, self.pb, 40)).ok)
        self.assertFalse(self.A.soumettre_transaction(self.tx(self.pa, self.pc, 40)).ok)

    def test_rejeu_rejete(self):
        t = self.tx(self.pa, self.pb, 20)
        self.A.soumettre_transaction(t)
        self.A.miner()
        resultat = self.A.soumettre_transaction(t.copie())
        self.assertFalse(resultat.ok)
        self.assertIn("rejeu", resultat.raison)


class TestImmuabiliteEtConsensus(BaseBlockchain):
    def test_tous_les_noeuds_ont_la_meme_tete(self):
        self.assertEqual({n.chaine.tete.hash for n in (self.A, self.B, self.C)}, {self.A.chaine.tete.hash})

    def test_falsification_detectee(self):
        self.A.soumettre_transaction(self.tx(self.pa, self.pb, 20))
        self.B.miner()
        self.C.chaine[2].transactions[1].montant = 2000
        self.assertFalse(self.valide(self.C))
        self.c.preuve_de_travail.miner(self.C.chaine[2])     # re-minage : toujours invalide
        self.assertFalse(self.valide(self.C))

    def test_noeud_corrompu_reprend_la_chaine_valide(self):
        self.A.soumettre_transaction(self.tx(self.pa, self.pb, 20))
        self.B.miner()
        self.C.chaine[2].transactions[1].montant = 2000
        self.A.miner()
        self.assertTrue(self.valide(self.C))
        self.assertEqual(self.C.chaine.tete.hash, self.A.chaine.tete.hash)

    def test_noeud_hors_ligne_se_resynchronise(self):
        self.B.mettre_hors_ligne()
        self.C.miner()
        self.assertLess(len(self.B.chaine), len(self.C.chaine))
        self.B.remettre_en_ligne()
        self.assertTrue(self.B.resoudre())
        self.assertEqual(self.B.chaine.tete.hash, self.C.chaine.tete.hash)

    def test_historique_tracable(self):
        self.A.soumettre_transaction(self.tx(self.pa, self.pc, 10))
        self.B.miner()
        lignes = self.c.consulter_chaine.historique(self.A.chaine, self.pc.adresse)
        self.assertEqual(len(lignes), 1)
        self.assertTrue(lignes[0].entrant)
        self.assertEqual(lignes[0].solde_cumule, 10)


if __name__ == "__main__":
    unittest.main()
