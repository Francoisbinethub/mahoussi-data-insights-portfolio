# Étude de cas 2 — Suivi & optimisation des stocks — Réseau de centres de santé

**MAHOUSSI DATA INSIGHTS** — *Turning Data into Better Decisions*

Étude de cas portfolio : nettoyage de données hétérogènes, construction d'indicateurs de pilotage
(consommation, taux de rotation, taux de rupture) et recommandations opérationnelles, à partir du
relevé mensuel brut de 5 centres de santé sur la période janvier–mars 2026.

## Contenu

| Fichier | Description |
|---|---|
| `02-Centre-Sante-Stock-Donnees-Brutes.pdf` | Export brut original (avant nettoyage) — conservé pour référence |
| `02-Centre-Sante-Stock-Rapport-Complet.pdf` | Rapport final (12 pages) : résumé exécutif, résultats détaillés, recommandations, méthodologie |
| `02-Centre-Sante-Stock-analyse_stock.py` | Script Python (pandas) qui reproduit le nettoyage et les calculs du rapport |

## Problème traité

Un réseau de 5 centres transmet chaque mois un relevé de stock (stock début, stock fin, ruptures).
Les relevés bruts contenaient plusieurs défauts typiques d'une saisie manuelle multi-sites :

- **Noms de centre** saisis sous 4 formats différents (`CENTRE-1`, `Centre 2`, `centre2`, `centre_5`...)
- **Dates** mélangeant texte libre (`janvier`, `Janv 2026`, `fevrier`...) et numéros de série Excel
  (`46023`, `46054`, `46082`)
- **3 valeurs de stock manquantes** (2 stock fin, 1 stock début)

## Méthode

1. Normalisation des noms de centre et des dates
2. Traitement des valeurs manquantes (conservées comme données absentes, jamais estimées)
3. Calcul des indicateurs dérivés : `consommation = stock_début − stock_fin`,
   `taux de consommation = consommation ÷ stock_début`, `taux de rupture = ruptures ÷ relevés`
4. Synthèse consolidée par centre et par mois

## Résultats clés

- **801 unités** consommées sur le réseau en 3 mois, en hausse de **+45,3%** entre janvier et mars
- **Centre 5** : seul centre à avoir connu une rupture (taux de 25%, vs 0% ailleurs)
- **Centre 2** : premier consommateur du réseau (26% de la consommation totale)
- **Taux de rupture moyen réseau** : 5,6% (1 rupture sur 18 relevés)

## Lancer le script

```bash
pip install pandas
python 02-Centre-Sante-Stock-analyse_stock.py
```

---
🔗 [Portfolio complet](https://mahoussidatainsights.netlify.app) · [Services sur ComeUp](https://comeup.com/fr/service/531473/convertir-vos-fichiers-et-analyser-vos-donnees-excel-avec-formules-tableaux-et-graphiques)
