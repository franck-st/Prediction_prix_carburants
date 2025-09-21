# Calcul des series hebdomadaires de prix :
# dernier prix de chaque station par semaine, puis moyenne des stations
import pandas as pd


# Méthode pour calculer la série hebdomadaire d'un carburant
# (dernier prix de chaque station par semaine, puis moyenne des stations)
# Si groupe est donné (ex. "departement" ou "pop"), on renvoie un tableau
# semaines x groupes au lieu d'une série nationale
def serie_hebdo(df_prix, carburant, groupe=None, stations=None):
    # On garde le carburant demandé
    df = df_prix[df_prix["carburant"] == carburant].copy()
    # On garde le dernier prix de chaque station par semaine (lundi-dimanche)
    df["semaine"] = df["date"].dt.to_period("W-SUN")
    dernier = df.sort_values("date").groupby(["semaine", "id_pdv"])["prix"].last()
    # On fait un tableau semaines x stations
    tableau = dernier.unstack("id_pdv")
    # On reporte le dernier prix connu de chaque station, mais seulement
    # 4 semaines : au-dela, on considère que la station est fermee
    tableau = tableau.ffill(limit=4)
    if groupe is None:
        # On fait la moyenne des stations
        return tableau.mean(axis=1)
    # On associe chaque station à son groupe (dernière année connue)
    map_groupe = (stations.sort_values("annee")
                  .drop_duplicates("id_pdv", keep="last")
                  .set_index("id_pdv")[groupe])
    groupes_colonnes = tableau.columns.to_series().map(map_groupe)
    # On fait la moyenne des stations de chaque groupe
    return tableau.T.groupby(groupes_colonnes).mean().T
