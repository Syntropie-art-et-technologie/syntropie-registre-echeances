# syntropie-registre-echeances — registre des obligations et échéances

*Un projet du laboratoire public de [Syntropie](https://syntropie.netlify.app), agence de production et d'ingénierie culturelle — Paris.*
*Contact : syntropie.art@gmail.com · GitHub : [Syntropie-art-et-technologie](https://github.com/Syntropie-art-et-technologie)*

---

## Français

### Ce que démontre ce projet

La méthode **D04 — Gestion automatisée des échéances et justificatifs** de la banque « Automatisation 2027 » de Syntropie (dossier Sintropia > IA, 03 Offres et commercial) : un registre centralisé des obligations opérationnelles, conventions, renouvellements et documents attendus. Prix de la méthode — estimation : installation 1 200–2 500 € HT, suivi 200–400 € HT/mois (à valider avant usage externe).

Le démonstrateur lit **4 conventions fictives** d'un centre culturel inventé (location de salle, subvention régionale, maintenance, résidence d'artiste) et en extrait :

- les **obligations datées** : chaque date française explicite (« 31 janvier 2027 », « 1er février 2027 ») devient une ligne du registre, avec la phrase de la convention qui la porte ;
- le **classement en criticité** : une échéance dont la phrase porte un engagement fort (résiliation, rapport final, paiement, versement, solde) est marquée critique — 5 sur les 12 obligations de la démonstration ;
- les **alertes à seuils** par rapport à une date de référence : dépassée, critique (≤ 7 jours), proche (≤ 30 jours), à venir ;
- la **liste des justificatifs manquants** par convention (attendus moins reçus) ;
- l'**historique des validations** nommées.

### Règle de double contrôle

C'est la vigilance centrale de la méthode D04. Une échéance **critique** validée par une première personne nommée reste au statut **« à confirmer »** ; elle ne passe à « confirmé » qu'après une **seconde validation par une personne distincte** — le système refuse la seconde validation de la même personne. Une échéance simple se confirme en une validation nommée. La démonstration le montre en actes : le loyer (critique, deux validations distinctes) est « confirmé », le rapport final de subvention (critique, une seule validation) reste « à confirmer ».

### Écarts assumés

- Extraction par expressions régulières sur des conventions au format texte propre ; les conventions réelles (PDF signés, scans) demandent la chaîne documentaire complète (OCR, relecture) — le registre, lui, ne change pas.
- La criticité repose sur un lexique d'engagements forts, ajustable par structure ; un mot absent du lexique laisse l'échéance en simple, jamais l'inverse.
- Date de référence figée au 15 janvier 2027 pour une démonstration reproductible ; en production, les alertes courent chaque jour.

### Architecture

```
syntropie-registre-echeances/
├── registre/
│   └── moteur.py    # extraction, criticité, registre, double contrôle, alertes
├── demo.py          # registre complet à date de référence fixe
├── data/
│   ├── conventions/ # 4 conventions fictives au format texte
│   ├── registre.csv, alertes.json, justificatifs_manquants.csv, historique_validations.json
└── tests/           # tests unitaires (unittest, bibliothèque standard)
```

### Utilisation

Aucune dépendance (Python 3.10+) :

```bash
python3 demo.py
python3 -m unittest discover -s tests -v
```

Résultats d'exécution réels : voir [RESULTATS.md](RESULTATS.md).

---

## English

**Obligations & deadlines register (Syntropie method D04).** Extracts every explicit French date from fictional agreements into an obligations register, flags critical deadlines (termination, final report, payment, disbursement), buckets alerts by threshold (overdue / ≤7 days / ≤30 days), lists missing supporting documents per agreement, and enforces the method's core safeguard: a critical deadline stays "to be confirmed" until a **second, distinct named person** validates it — same-person double validation is refused. Named validation history included. Real run results in [RESULTATS.md](RESULTATS.md).
