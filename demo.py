"""Démonstration : registre complet à la date de référence du 15 janvier 2027.

Écrit dans data/ : registre.csv, alertes.json, justificatifs_manquants.csv,
historique_validations.json. Deux validations de démonstration montrent le
double contrôle : l'échéance critique du loyer reçoit deux validations de
personnes distinctes et passe « confirmé » ; le rapport final de subvention
n'en reçoit qu'une et reste « à confirmer ».
"""

import csv
import json
import os
from datetime import date

from registre.moteur import Registre, alertes, charger_dossier

ICI = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ICI, "data")
REFERENCE = date(2027, 1, 15)


def main():
    obligations, pieces = charger_dossier(os.path.join(DATA, "conventions"))
    registre = Registre(obligations)

    # Loyer (critique) : double contrôle complet par deux personnes distinctes.
    loyer = next(o for o in obligations
                 if o["source"].startswith("conv-2027-001") and o["critique"]
                 and "loyer" in o["intitule"].lower())
    registre.valider(loyer["id"], "Hélène Roux (démo)", "2027-01-12")
    registre.valider(loyer["id"], "Marc Aubry (démo)", "2027-01-13")

    # Rapport final de subvention (critique) : une seule validation → à confirmer.
    rapport = next(o for o in obligations
                   if o["source"].startswith("conv-2027-002") and o["critique"]
                   and "rapport" in o["intitule"].lower())
    registre.valider(rapport["id"], "Hélène Roux (démo)", "2027-01-12")

    with open(os.path.join(DATA, "registre.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "source", "echeance", "critique", "statut", "intitule"])
        for o in obligations:
            w.writerow([o["id"], o["source"], o["echeance"],
                        "oui" if o["critique"] else "non",
                        registre.statut(o["id"]), o["intitule"]])

    seuils = alertes(obligations, REFERENCE)
    with open(os.path.join(DATA, "alertes.json"), "w", encoding="utf-8") as f:
        json.dump({"reference": REFERENCE.isoformat(), "seuils": seuils},
                  f, ensure_ascii=False, indent=2)

    with open(os.path.join(DATA, "justificatifs_manquants.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source", "justificatif_manquant"])
        total_manquants = 0
        for p in pieces:
            for m in p["manquants"]:
                w.writerow([p["source"], m])
                total_manquants += 1

    with open(os.path.join(DATA, "historique_validations.json"), "w", encoding="utf-8") as f:
        json.dump(registre.historique, f, ensure_ascii=False, indent=2)

    statuts = {}
    for o in obligations:
        s = registre.statut(o["id"])
        statuts[s] = statuts.get(s, 0) + 1
    print(f"Conventions lues             : {len(pieces)}")
    print(f"Obligations extraites        : {len(obligations)} "
          f"({sum(1 for o in obligations if o['critique'])} critiques)")
    print(f"Alertes au {REFERENCE} : dépassées {len(seuils['depassee'])}, "
          f"critiques {len(seuils['critique'])}, proches {len(seuils['proche'])}, "
          f"à venir {len(seuils['a_venir'])}")
    print(f"Justificatifs manquants      : {total_manquants}")
    print(f"Statuts                      : {statuts}")
    print(f"Validations journalisées     : {len(registre.historique)}")
    print("Sorties : data/registre.csv ; data/alertes.json ; "
          "data/justificatifs_manquants.csv ; data/historique_validations.json")


if __name__ == "__main__":
    main()
