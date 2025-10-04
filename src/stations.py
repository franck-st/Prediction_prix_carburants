# Variables par station pour le clustering et la classification
# Fenetre : du 01/09/2024 au 31/08/2025 (gazole)
import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree

from series import serie_hebdo

DATE_DEBUT = "2024-09-01"
DATE_FIN = "2025-08-31"


# Méthode pour construire les variables des stations sur la fenêtre
# prix_tous : prix de tous les carburants (id_pdv, date, carburant, prix)
# stations : table des stations (id_pdv, services, pop, latitude, longitude, annee)
def construire_variables(prix_tous, stations):
    # On garde la fenêtre du 01/09/2024 au 31/08/2025 inclus
    fin = pd.Timestamp(DATE_FIN) + pd.Timedelta(days=1)
    prix_tous = prix_tous[(prix_tous["date"] >= DATE_DEBUT) & (prix_tous["date"] < fin)]

    # On garde le gazole pour les prix hebdomadaires
    gazole = prix_tous[prix_tous["carburant"] == "Gazole"].copy()
    gazole["semaine"] = gazole["date"].dt.to_period("W-SUN")

    # Dernier prix de chaque station par semaine : tableau semaines x stations
    dernier = gazole.sort_values("date").groupby(["semaine", "id_pdv"])["prix"].last()
    tableau = dernier.unstack("id_pdv")

    # Moyenne nationale du gazole sur la même fenêtre
    national = serie_hebdo(gazole, "Gazole")

    # Écart à la moyenne nationale, semaine par semaine
    ecarts = tableau.sub(national, axis=0)

    # On rassemble les variables, une ligne par station
    variables = pd.DataFrame(index=tableau.columns)
    variables["ecart_moyen"] = ecarts.mean()
    variables["ecart_type"] = ecarts.std()
    variables["nb_semaines"] = tableau.notna().sum()

    # Changements de prix par mois (sur les 12 mois de la fenêtre)
    nb_prix = gazole.groupby("id_pdv").size()
    variables["changements_mois"] = nb_prix / 12

    # Nombre de carburants vendus par la station
    variables["nb_carburants"] = prix_tous.groupby("id_pdv")["carburant"].nunique()

    # Informations de la station (dernière année connue)
    info = (stations.sort_values("annee")
            .drop_duplicates("id_pdv", keep="last")
            .set_index("id_pdv"))
    variables["nb_services"] = info["nb_services"]
    variables["autoroute"] = (info["pop"] == "A").astype(int)
    variables["automate_24"] = info["services"].str.contains("24/24", na=False).astype(int)
    variables["latitude"] = info["latitude"]
    variables["longitude"] = info["longitude"]
    variables["departement"] = info["departement"]

    # On ne garde que les stations avec au moins 26 semaines de prix
    variables = variables[variables["nb_semaines"] >= 26]
    return variables


# Méthode pour ajouter le nombre de stations voisines dans un rayon de 5 km
def ajouter_concurrents(variables):
    # On ne garde que les stations avec des coordonnées valides
    valides = variables.dropna(subset=["latitude", "longitude"])
    coords = np.radians(valides[["latitude", "longitude"]].values)

    # Arbre de recherche spatial avec la distance haversine (grande cercle)
    arbre = BallTree(coords, metric="haversine")

    # Rayon de 5 km converti en radians (rayon terrestre environ 6371 km)
    voisins = arbre.query_radius(coords, r=5 / 6371, count_only=True)

    # On enlève la station elle-même du compte
    variables["nb_concurrents"] = np.nan
    variables.loc[valides.index, "nb_concurrents"] = voisins - 1
    return variables
