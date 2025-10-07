# Préparation des agrégats pour l'application Streamlit
# Produit des fichiers légers dans Application/agregats/ (moins de 2 Mo au total)
import os

import pandas as pd
from sklearn.linear_model import LinearRegression

from series import serie_hebdo
from stations import construire_variables

DOSSIER = "Application/agregats"


# Méthode pour charger le Brent converti en euros par litre
def charger_brent():
    brent = pd.read_csv("Donnees/brutes/brent.csv", parse_dates=["observation_date"])
    eurusd = pd.read_csv("Donnees/brutes/eurusd.csv", parse_dates=["observation_date"])
    cours = brent.merge(eurusd, on="observation_date")
    cours = cours.rename(columns={"DCOILBRENTEU": "brent_usd", "DEXUSEU": "eurusd"})
    cours["brent_eur_l"] = cours["brent_usd"] / cours["eurusd"] / 158.987
    cours = cours.set_index("observation_date").sort_index()
    cours["brent_eur_l"] = cours["brent_eur_l"].ffill()
    brent_hebdo = cours["brent_eur_l"].resample("W-SUN").mean()
    brent_hebdo.index = brent_hebdo.index.to_period("W-SUN")
    return brent_hebdo


# Méthode pour écrire les séries hebdomadaires nationales (gazole et E10)
def agregat_series(series):
    tableau = pd.concat(series, axis=1)
    tableau.index = tableau.index.to_timestamp(how="end")
    tableau.to_csv(f"{DOSSIER}/series_nationales.csv")
    print("series_nationales.csv :", len(tableau), "semaines")


# Méthode pour écrire le prix moyen et le nombre de stations par département
def agregat_departements(prix_recents, stations):
    variables = construire_variables(prix_recents, stations)
    # Prix moyen national sur la fenêtre, pour repasser en prix absolu
    fin = pd.Timestamp("2025-08-31") + pd.Timedelta(days=1)
    gazole = prix_recents[(prix_recents["carburant"] == "Gazole")
                          & (prix_recents["date"] >= "2024-09-01")
                          & (prix_recents["date"] < fin)]
    national_moyen = serie_hebdo(gazole, "Gazole").mean()
    par_dep = variables.groupby("departement").agg(
        ecart_moyen=("ecart_moyen", "mean"), nb_stations=("ecart_moyen", "size"))
    par_dep["prix_moyen"] = national_moyen + par_dep["ecart_moyen"]
    par_dep[["prix_moyen", "nb_stations"]].round(4).to_csv(f"{DOSSIER}/prix_departements.csv")
    print("prix_departements.csv :", len(par_dep), "départements")


# Méthode pour écrire la prévision à 4 semaines (gazole, régression linéaire)
def agregat_prevision(gazole, brent_hebdo):
    data = pd.concat([gazole.rename("prix"), brent_hebdo.rename("brent")], axis=1).dropna()
    data["mois"] = data.index.month
    v = data["prix"].diff()
    vb = data["brent"].diff()
    for k in range(1, 5):
        data[f"var_{k}"] = v.shift(k - 1)
        data[f"brent_var_{k}"] = vb.shift(k - 1)
    data["niveau"] = data["prix"]
    data["ecart"] = data["prix"] - data["brent"]
    data["cible"] = data["prix"].shift(-4) - data["prix"]
    data = data.dropna()
    features = ["var_1", "var_2", "var_3", "var_4", "niveau", "brent",
                "brent_var_1", "brent_var_2", "brent_var_3", "brent_var_4", "ecart", "mois"]
    X = data[features]
    y = data["cible"]
    split = len(data) - 52
    modele = LinearRegression().fit(X.iloc[:split], y.iloc[:split])
    pred = modele.predict(X.iloc[split:])
    resultat = pd.DataFrame({
        "prix_reel": X.iloc[split:]["niveau"] + y.iloc[split:],
        "prix_prevu": X.iloc[split:]["niveau"] + pred,
    })
    resultat.index = resultat.index.to_timestamp(how="end")
    resultat.to_csv(f"{DOSSIER}/prevision_4semaines.csv")
    print("prevision_4semaines.csv :", len(resultat), "semaines")


if __name__ == "__main__":
    os.makedirs(DOSSIER, exist_ok=True)

    # On charge les prix de toutes les années et le Brent
    prix = {a: pd.read_parquet(f"Donnees/nettoyees/prix_{a}.parquet") for a in range(2007, 2026)}
    brent_hebdo = charger_brent()

    # Séries nationales hebdo du gazole et de l'E10
    series = {}
    for carburant in ["Gazole", "E10"]:
        df = pd.concat([prix[a][prix[a]["carburant"] == carburant] for a in prix])
        series[carburant] = serie_hebdo(df, carburant)
    agregat_series(series)

    # Départements : on recharge les deux dernières années et les stations
    p24 = pd.read_parquet("Donnees/nettoyees/prix_2024.parquet")
    p25 = pd.read_parquet("Donnees/nettoyees/prix_2025.parquet")
    prix_recents = pd.concat([p24, p25])
    stations = pd.read_parquet("Donnees/nettoyees/stations.parquet")
    stations = stations[stations["annee"] >= 2024]
    agregat_departements(prix_recents, stations)

    # Prévision à 4 semaines sur le gazole
    agregat_prevision(series["Gazole"], brent_hebdo)

    total = sum(os.path.getsize(f"{DOSSIER}/{f}") for f in os.listdir(DOSSIER))
    print("Taille totale des agrégats :", total // 1024, "Ko")
