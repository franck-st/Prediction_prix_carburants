# Données

## Sources
- Prix des carburants : `donnees.roulez-eco.fr/opendata/annee/AAAA` (2007 à 2025), un zip par année
  contenant `PrixCarburants_annuel_AAAA.xml` (encodage ISO-8859-1).
- Brent (`DCOILBRENTEU`) et euro/dollar (`DEXUSEU`) : `fred.stlouisfed.org`, du 01/01/2007 au 31/08/2025.

## Fichiers produits (dans `Donnees/`, non versionné)
- `Donnees/brutes/` : les zip annuels + `brent.csv` + `eurusd.csv`.
- `Donnees/nettoyees/prix_AAAA.parquet` : `id_pdv, date, carburant, prix` (€/L) — 57,9 M de prix au total.
- `Donnees/nettoyees/stations.parquet` : `id_pdv, latitude, longitude, cp, pop, adresse, ville,
  services, nb_services, departement, annee` (223 618 lignes, 18 927 stations distinctes).
- `Donnees/agregats/` : séries hebdomadaires et variables par station (produits par `src/` et les notebooks).

## Nettoyage (`src/lecture_xml.py`, `src/nettoyage.py`)
- Lecture en flux (`iterparse`) directement dans le zip : mémoire constante, même pour 2022 (378 Mo de XML).
- Prix : valeur > 10 = millièmes d'euro → division par 1000 (999 → 0,999 €) ; sinon euros.
- Bornes : prix hors de [0,2 ; 4] €/L rejetés et comptés ; prix sans nom de carburant rejetés.
- Dates : formats variables selon les années ; filtre date ≤ 31/08/2025 inclus (constante `DATE_FIN`).
- Coordonnées : divisées par 100 000 ; vides ou nulles → NaN.
- Villes : majuscules, accents enlevés, tirets/apostrophes → espaces, ST → SAINT
  (5 469 noms distincts en 2007 → 4 382 après nettoyage).
- Département : 2 premiers chiffres du code postal (5 caractères, zéro conservé) ;
  Corse 2A/2B (20000-20199 et 20700 → 2A) ; outre-mer 97x sur 3 chiffres.

## Série hebdomadaire (`src/series.py`)
- Dernier prix de chaque station par semaine (lundi-dimanche), tableau semaines × stations.
- Report du dernier prix limité à 4 semaines (`ffill(limit=4)`) : une station fermée ne garde pas
  son prix indéfiniment (sans limite, la moyenne 2025 du gazole est sous-estimée de 8 centimes).
- Moyenne des stations : même poids pour chaque station.
