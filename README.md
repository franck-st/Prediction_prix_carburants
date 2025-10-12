# Prix des carburants en France — quand et où faire le plein ?

Projet de L3 informatique : analyse de données et data science sur les prix des carburants
en France, de 2007 au 31/08/2025. Question centrale : **quand et où faire le plein ?**

## Données
- Prix des stations-service : donnees.roulez-eco.fr (XML annuels 2007-2025, 57,9 M de prix).
- Brent et taux euro/dollar : FRED (fred.stlouisfed.org).
- Détail dans [docs/donnees.md](docs/donnees.md).

## Contenu
- `src/` : téléchargement, lecture XML en flux, nettoyage, séries hebdomadaires, variables
  par station, agrégats pour l'application.
- `Analyse/` : nettoyage, tendances (années, villes, départements, autoroute), lien avec le Brent.
- `Prediction/` : prévision à 1 et 4 semaines, scénarios à 5 ans.
- `Segmentation/` : clustering des stations (KMeans, ACP, carte).
- `Classification/` : stations durablement moins chères (régression logistique, Random Forest).
- `Application/` : application Streamlit (3 onglets) lisant `Application/agregats/`.
- `tests/` : tests de la lecture XML et de la moyenne hebdomadaire.
- `docs/` : données et résultats détaillés.

## Résultats principaux
- 57 864 030 prix analysés (18 927 stations) ; pic du gazole en 2022 (1,87 €/L), des essences en 2023.
- En 2025, l'autoroute coûte +0,17 €/L par rapport à la route ; Paris est le département le plus
  cher (1,80 €/L), le Finistère le moins cher (1,60 €/L).
- Prévision : le modèle naïf (prix inchangé) bat tous les modèles à 1 et 4 semaines
  (MAE 1,37 centime/L à 1 semaine sur le gazole).
- Clustering : 4 groupes de stations, dont 414 stations d'autoroute (+0,154 €/L).
- Classification « station moins chère que son département » : ROC AUC 0,70 sans variable de prix.
- Lien avec le pétrole : corrélation 0,70 avec le Brent, et les prix montent plus vite
  qu'ils ne baissent (pente 1,23 contre 0,96).

## Lancer le projet
```bash
uv venv --python 3.13.3 .venv
uv pip install --python .venv -r requirements.txt
python src/telechargement.py        # télécharge les données (long)
python src/export_parquet.py        # génère les parquet (long)
python src/agregats_app.py          # prépare les agrégats de l'application
streamlit run Application/app.py    # lance l'application
python -m pytest -q                 # lance les tests
```
Les notebooks s'exécutent avec Jupyter ou nbconvert.

## Limites
- Données arrêtées au 31/08/2025 ; l'outre-mer est quasi absent des fichiers de prix.
- Quelques noms de villes restent anomaliques dans les données sources (vides, « ????? »).
- La prévision bat difficilement le modèle naïf : les variations hebdomadaires sont très bruitées.
- La classification plafonne à ROC AUC 0,70 sans informations de prix (enseigne, trafic manquants).
- Les scénarios à 5 ans supposent des taxes constantes.
