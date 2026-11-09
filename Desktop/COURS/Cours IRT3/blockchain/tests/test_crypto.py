import unittest

from infrastructure.crypto.hacheur_sha256 import HacheurSha256
from infrastructure.crypto.signature_ecdsa import SignatureEcdsa


class TestCrypto(unittest.TestCase):
    def setUp(self):
        self.ecdsa = SignatureEcdsa()
        self.prive = self.ecdsa.generer_cle_privee()
        self.publique = self.ecdsa.cle_publique(self.prive)
        self.message = HacheurSha256().hacher("bonjour")

    def test_sha256_connu(self):
        self.assertEqual(HacheurSha256().hacher(""),
                         "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")

    def test_signature_valide(self):
        sig = self.ecdsa.signer(self.prive, self.message)
        self.assertTrue(self.ecdsa.verifier(self.publique, self.message, sig))

    def test_signature_refusee_si_message_change(self):
        sig = self.ecdsa.signer(self.prive, self.message)
        autre = HacheurSha256().hacher("au revoir")
        self.assertFalse(self.ecdsa.verifier(self.publique, autre, sig))

    def test_signature_refusee_avec_autre_cle(self):
        sig = self.ecdsa.signer(self.prive, self.message)
        autre_cle = self.ecdsa.cle_publique(self.ecdsa.generer_cle_privee())
        self.assertFalse(self.ecdsa.verifier(autre_cle, self.message, sig))

    def test_cle_publique_sur_la_courbe(self):
        self.assertTrue(self.ecdsa.cle_publique_valide(self.publique))
        self.assertFalse(self.ecdsa.cle_publique_valide("00" * 64))
        self.assertFalse(self.ecdsa.cle_publique_valide("pas-hex"))


if __name__ == "__main__":
    unittest.main()
