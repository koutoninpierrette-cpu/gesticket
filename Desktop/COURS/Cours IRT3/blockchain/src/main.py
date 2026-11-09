#!/usr/bin/env python3
"""Point d'entrée : construit le conteneur et lance la démonstration.

Projet éducatif : ne pas utiliser pour protéger de vrais fonds.
"""
import argparse
import sys

from conteneur import Conteneur
from domaine.parametres import Parametres
from presentation.annuaire import Annuaire
from presentation.presentateur_console import PresentateurConsole
from presentation.scenario_demonstration import ScenarioDemonstration


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")    # caractères accentués sous Windows

    arguments = argparse.ArgumentParser(description="Mini-blockchain pédagogique")
    arguments.add_argument("--difficulte", type=int, default=4,
                           help="nombre de zéros exigés au début du hash (défaut : 4)")
    options = arguments.parse_args()

    c = Conteneur(Parametres(difficulte=options.difficulte))
    annuaire = Annuaire(c.parametres)
    ecran = PresentateurConsole(c.consulter_chaine, annuaire)
    ScenarioDemonstration(
        parametres=c.parametres,
        creer_portefeuille=c.creer_portefeuille,
        creer_transaction=c.creer_transaction,
        creer_reseau=c.creer_reseau,
        consultation=c.consulter_chaine,
        fabrique_bloc=c.fabrique_bloc,
        preuve=c.preuve_de_travail,
        annuaire=annuaire,
        ecran=ecran,
    ).executer()


if __name__ == "__main__":
    main()
