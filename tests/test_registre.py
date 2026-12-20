import os
import unittest
from datetime import date

from registre.moteur import Registre, alertes, charger_dossier, extraire_convention

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = os.path.join(ICI, "data", "conventions")


class TestExtraction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obligations, cls.pieces = charger_dossier(DOSSIER)

    def test_nombre_obligations(self):
        # 3 (location) + 3 (subvention) + 2 (maintenance) + 4 (résidence).
        self.assertEqual(len(self.obligations), 12)

    def test_dates_critiques_marquees(self):
        critiques = [o for o in self.obligations if o["critique"]]
        # Loyer payable, résiliation, rapport final, solde, versement bourse.
        self.assertEqual(len(critiques), 5)

    def test_premier_du_mois(self):
        echeances = {o["echeance"] for o in self.obligations}
        self.assertIn("2027-02-01", echeances)  # « 1er février 2027 »

    def test_justificatifs_manquants(self):
        manquants = {p["source"]: p["manquants"] for p in self.pieces}
        self.assertEqual(manquants["conv-2027-001-location-salle.txt"],
                         ["avis d'imposition foncière"])
        self.assertEqual(manquants["conv-2027-002-subvention-region.txt"],
                         ["rapport d'activité final", "bilan financier certifié"])
        self.assertEqual(manquants["conv-2027-003-maintenance-ascenseur.txt"], [])

    def test_alertes_a_seuils(self):
        seuils = alertes(self.obligations, date(2027, 1, 15))
        self.assertEqual(len(seuils["depassee"]), 0)
        self.assertEqual(len(seuils["critique"]), 2)   # 15 et 20 janvier
        self.assertEqual(len(seuils["proche"]), 3)     # 31 janv., 1er et 10 févr.
        self.assertEqual(len(seuils["a_venir"]), 7)


class TestDoubleControle(unittest.TestCase):
    def setUp(self):
        obligations, _ = charger_dossier(DOSSIER)
        self.registre = Registre(obligations)
        self.critique = next(o for o in obligations if o["critique"])
        self.simple = next(o for o in obligations if not o["critique"])

    def test_critique_une_validation_reste_a_confirmer(self):
        statut = self.registre.valider(self.critique["id"], "Personne A", "2027-01-12")
        self.assertEqual(statut, "a_confirmer")

    def test_critique_meme_personne_refusee(self):
        self.registre.valider(self.critique["id"], "Personne A", "2027-01-12")
        with self.assertRaises(ValueError):
            self.registre.valider(self.critique["id"], "Personne A", "2027-01-13")

    def test_critique_seconde_personne_confirme(self):
        self.registre.valider(self.critique["id"], "Personne A", "2027-01-12")
        statut = self.registre.valider(self.critique["id"], "Personne B", "2027-01-13")
        self.assertEqual(statut, "confirme")
        self.assertEqual(len(self.registre.historique), 2)

    def test_simple_une_validation_confirme(self):
        statut = self.registre.valider(self.simple["id"], "Personne A", "2027-01-12")
        self.assertEqual(statut, "confirme")

    def test_validation_sans_nom_refusee(self):
        with self.assertRaises(ValueError):
            self.registre.valider(self.simple["id"], "  ", "2027-01-12")


if __name__ == "__main__":
    unittest.main()
