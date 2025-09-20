# Calcul des series hebdomadaires de prix :
# dernier prix de chaque station par semaine, puis moyenne des stations
import pandas as pd


# Méthode pour calculer la série hebdomadaire d'un carburant
# (dernier prix de chaque station par semaine, puis moyenne des stations)
def serie_hebdo(df_prix, carburant):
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
    # On fait la moyenne des stations
    return tableau.mean(axis=1)
