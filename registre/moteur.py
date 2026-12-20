"""Registre des obligations et échéances (méthode D04).

Extraction des dates depuis des conventions, classement des obligations,
alertes à seuils, justificatifs manquants, historique des validations.
Règle de double contrôle : une échéance critique (résiliation, rapport final,
paiement, versement) reste au statut « à confirmer » tant qu'une seconde
validation, par une personne nommée distincte de la première, n'a pas eu lieu.
"""

import os
import re
import unicodedata
from datetime import date

MOIS = {
    "janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6,
    "juillet": 7, "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11,
    "decembre": 12,
}

PATRON_DATE = re.compile(
    r"(1er|\d{1,2})\s+(janvier|février|fevrier|mars|avril|mai|juin|juillet|août|aout|"
    r"septembre|octobre|novembre|décembre|decembre)\s+(\d{4})",
    re.IGNORECASE,
)

# Mots qui rendent une échéance critique (double contrôle exigé).
MOTS_CRITIQUES = ["resili", "rapport final", "rapport d'activite final",
                  "payable", "versement", "solde de la subvention"]


def normaliser(texte):
    texte = unicodedata.normalize("NFKD", texte.lower())
    return "".join(c for c in texte if not unicodedata.combining(c))


def _date_depuis(m):
    jour = 1 if m.group(1).lower() == "1er" else int(m.group(1))
    return date(int(m.group(3)), MOIS[normaliser(m.group(2))], jour)


def _liste_apres(texte, etiquette):
    m = re.search(etiquette + r"\s*:\s*(.+)", texte)
    if not m:
        return []
    brut = m.group(1).strip().rstrip(".")
    if brut.lower() in ("aucun", "néant", "neant"):
        return []
    return [item.strip() for item in brut.split(",") if item.strip()]


def extraire_convention(texte, source):
    """Obligations datées + justificatifs d'une convention (texte libre)."""
    corps = texte.split("Justificatifs attendus")[0]
    corps = re.sub(r"\s+", " ", corps)
    phrases = [p.strip() for p in re.split(r"\.\s+", corps) if p.strip()]
    obligations = []
    for phrase in phrases:
        for m in PATRON_DATE.finditer(phrase):
            obligations.append({
                "source": source,
                "intitule": (phrase[:140] + "…") if len(phrase) > 140 else phrase,
                "echeance": _date_depuis(m).isoformat(),
                "critique": any(mot in normaliser(phrase) for mot in MOTS_CRITIQUES),
            })
    attendus = _liste_apres(texte, "Justificatifs attendus")
    recus = _liste_apres(texte, "Justificatifs reçus")
    return obligations, {"source": source, "attendus": attendus, "recus": recus,
                         "manquants": [a for a in attendus if a not in recus]}


def charger_dossier(chemin):
    obligations, pieces = [], []
    for nom in sorted(os.listdir(chemin)):
        if nom.endswith(".txt"):
            with open(os.path.join(chemin, nom), encoding="utf-8") as f:
                obs, p = extraire_convention(f.read(), nom)
            obligations.extend(obs)
            pieces.append(p)
    for i, ob in enumerate(obligations, 1):
        ob["id"] = f"O{i:03d}"
    return obligations, pieces


class Registre:
    """Registre vivant : validations nommées, double contrôle des critiques."""

    def __init__(self, obligations):
        self.obligations = {o["id"]: o for o in obligations}
        self.validations = {o["id"]: [] for o in obligations}
        self.historique = []

    def valider(self, obligation_id, personne, date_validation):
        if not personne or not personne.strip():
            raise ValueError("La validation exige une personne nommée.")
        ob = self.obligations[obligation_id]
        deja = [v["personne"] for v in self.validations[obligation_id]]
        if personne in deja:
            if ob["critique"]:
                raise ValueError(
                    "Double contrôle : la seconde validation doit venir "
                    "d'une personne distincte.")
            raise ValueError("Cette obligation est déjà validée par cette personne.")
        if self.statut(obligation_id) == "confirme":
            raise ValueError("Obligation déjà confirmée.")
        entree = {"obligation_id": obligation_id, "personne": personne,
                  "date_validation": date_validation}
        self.validations[obligation_id].append(entree)
        self.historique.append(entree)
        return self.statut(obligation_id)

    def statut(self, obligation_id):
        ob = self.obligations[obligation_id]
        personnes = {v["personne"] for v in self.validations[obligation_id]}
        if not personnes:
            return "en_attente"
        if ob["critique"] and len(personnes) < 2:
            return "a_confirmer"
        return "confirme"


def alertes(obligations, reference):
    """Classement à seuils par rapport à une date de référence."""
    seuils = {"depassee": [], "critique": [], "proche": [], "a_venir": []}
    for ob in obligations:
        jours = (date.fromisoformat(ob["echeance"]) - reference).days
        if jours < 0:
            seuils["depassee"].append(ob["id"])
        elif jours <= 7:
            seuils["critique"].append(ob["id"])
        elif jours <= 30:
            seuils["proche"].append(ob["id"])
        else:
            seuils["a_venir"].append(ob["id"])
    return seuils
