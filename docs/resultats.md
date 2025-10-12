# Résultats

## Analyse (2007 - 31/08/2025)
| Fait | Chiffre |
|---|---|
| Prix collectés | 57 864 030 (19 années, 18 927 stations) |
| Point bas | 2009 (gazole 1,01 €/L) |
| Pic gazole | 2022 (1,87 €/L) |
| Pic essences | 2023 (SP95 1,90, SP98 1,95, E10 1,87 €/L) |
| 2025 (janvier-août) | gazole 1,64 €/L, E10 1,71 €/L |
| Autoroute vs route | +0,12 €/L en moyenne, +0,17 €/L en 2025 |
| Département le moins cher (2025) | Finistère (29) : 1,60 €/L |
| Départements les plus chers (2025) | Paris (75) : 1,80 €/L, Corse-du-Sud (2A) : 1,75 €/L |
| Brent / pompe | corrélation 0,70 sans retard (0,68 à 4 semaines) |
| Asymétrie | pente 1,23 à la hausse du Brent contre 0,96 à la baisse |

## Prévision (variation du prix, test = 52 dernières semaines, MAE en centimes/L)
| Modèle | Gazole h=1 | Gazole h=4 | E10 h=1 | E10 h=4 |
|---|---|---|---|---|
| Naïf (variation nulle) | 1,37 | 3,71 | 1,09 | 2,63 |
| Régression linéaire | 1,44 | 3,83 | 1,24 | 2,92 |
| Random Forest | 1,48 | 4,38 | 1,17 | 3,11 |
| Gradient boosting | 1,51 | 4,72 | 1,30 | 4,63 |

- Le modèle naïf bat tous les modèles : prédire les variations hebdomadaires est très difficile.
- En validation glissante (TimeSeriesSplit, h=1), la régression linéaire est meilleure (1,27),
  mais pas sur le test final.
- Le Random Forest n'extrapole pas : entraîné avant 2022, il ne voit pas la hausse de 2022
  (réel +0,51 c€/semaine, max +24,4 ; prédit -0,09, max +2,5).
- Scénarios 5 ans (ce ne sont pas des prévisions) : prix = 0,77 + 1,53 × Brent (R² = 0,50) ;
  Brent 50/70/100 $ → 1,18 / 1,34 / 1,59 €/L (taux euro/dollar 1,1695, taxes constantes).

## Clustering (7 935 stations, gazole 09/2024 - 08/2025)
- k = 4 retenu (silhouette maximale à k=2 = 0,49, mais k=4 donne des groupes plus lisibles).
- Groupes : stations simples (2 717), très concurrentielles (1 315), autoroute (414, +0,154 €/L),
  automates 24/24 (3 489).
- ACP sur 2 axes : 41 % de la variance.

## Classification (station dans le tiers le moins cher de son département)
- Cible : 2 671 stations (33,7 %), 96 départements ; variables sans information de prix uniquement.
- Découpage simple : régression logistique F1 0,55 / ROC AUC 0,71 ; Random Forest 0,41 / 0,66 ;
  référence (dummy) 0 / 0,5.
- GroupKFold par département : logistique 0,55 / 0,70, Random Forest 0,43 / 0,66 (quasi identique).
- Importances par permutation faibles (< 0,02), certaines négatives : sans prix, sans enseigne ni
  trafic, on plafonne à ROC AUC 0,70.
