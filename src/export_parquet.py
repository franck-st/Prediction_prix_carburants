# Script pour generer les fichiers parquet a partir des zip telecharges :
# un prix_AAAA.parquet par annee et une table stations.parquet pour toutes les annees
import os

import pandas as pd

from lecture_xml import lire_annee
from nettoyage import nettoyer_prix, nettoyer_stations

DOSSIER_BRUT = "Donnees/brutes"
DOSSIER_NET = "Donnees/nettoyees"
ANNEES = range(2007, 2026)


# Méthode pour exporter une annee : lit le zip, nettoie et ecrit le parquet des prix
def exporter_annee(annee):
    chemin_zip = f"{DOSSIER_BRUT}/PrixCarburants_annuel_{annee}.zip"
    stations, prix = lire_annee(chemin_zip)
    stations = nettoyer_stations(stations)
    prix = nettoyer_prix(prix)
    # On ajoute l'annee pour retrouver la station dans la table globale
    stations["annee"] = annee
    # On ecrit les prix de l'annee
    chemin = f"{DOSSIER_NET}/prix_{annee}.parquet"
    prix.to_parquet(chemin, index=False)
    print(f"  -> {chemin} : {len(prix)} prix")
    return stations


if __name__ == "__main__":
    os.makedirs(DOSSIER_NET, exist_ok=True)
    toutes_stations = []
    # On traite les annees une par une pour ne pas dépasser la memoire
    for annee in ANNEES:
        print(f"Annee {annee}")
        toutes_stations.append(exporter_annee(annee))
    # On ecrit la table des stations de toutes les annees
    pd.concat(toutes_stations).to_parquet(f"{DOSSIER_NET}/stations.parquet", index=False)
    print("Export termine.")
