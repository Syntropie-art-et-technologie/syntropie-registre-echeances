# Résultats d'exécution — syntropie-registre-echeances

Exécutions réelles du 20 décembre 2026 (Python 3.12.3).

## Démonstration

```
$ python3 demo.py
Conventions lues             : 4
Obligations extraites        : 12 (5 critiques)
Alertes au 2027-01-15 : dépassées 0, critiques 2, proches 3, à venir 7
Justificatifs manquants      : 3
Statuts                      : {'confirme': 1, 'en_attente': 10, 'a_confirmer': 1}
Validations journalisées     : 3
Sorties : data/registre.csv ; data/alertes.json ; data/justificatifs_manquants.csv ; data/historique_validations.json
```

Les 12 obligations : 3 (location) + 3 (subvention) + 2 (maintenance) + 4 (résidence, dont le « 1er février 2027 »). Les 5 critiques : loyer payable, résiliation, rapport final, solde de subvention, versement de la bourse. Les 3 justificatifs manquants : avis d'imposition foncière (location), rapport d'activité final et bilan financier certifié (subvention). Le double contrôle est visible dans les statuts : 1 « confirmé » (le loyer, deux validations distinctes), 1 « à confirmer » (le rapport final, une seule validation).

## Tests

```
$ python3 -m unittest discover -s tests
Ran 10 tests in 0.007s
OK
```

10 tests : nombre exact d'obligations extraites, marquage des 5 dates critiques, lecture du « 1er », justificatifs manquants par convention, répartition exacte des alertes à la date de référence, échéance critique restant « à confirmer » après une validation, refus de la seconde validation par la même personne, confirmation par une seconde personne distincte, confirmation en une validation d'une échéance simple, refus d'une validation sans nom.
