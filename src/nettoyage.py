# Nettoyage des prix et des coordonnees apres la lecture des XML
import re
import unicodedata

import pandas as pd

# Date finale des donnees : on ne garde rien apres le 31/08/2025
# (le fichier 2025 contient toute l'annee)
DATE_FIN = "2025-08-31"

# Bornes acceptables pour un prix en euros par litre
PRIX_MIN = 0.2
PRIX_MAX = 4.0


# Méthode pour convertir les prix en euros par litre
# Sur les premieres annees, les prix sont en milliemes d'euro (999 = 0,999 euro)
def convertir_prix(prix):
    # On convertit en nombre
    p = pd.to_numeric(prix, errors="coerce")
    # On divise par 1000 les valeurs superieures a 10 (milliemes d'euro)
    return p.where(p <= 10, p / 1000)


# Méthode pour retrouver le département à partir du code postal
def departement(cp):
    if pd.isna(cp):
        return None
    # On garde 5 caracteres pour ne pas perdre le zero du debut
    cp = str(cp).zfill(5)
    if cp[:2] == "20":
        # Corse : 2A pour 20000-20199 et 20700, 2B pour 20200-20699
        if cp[:3] in ("200", "201") or cp == "20700":
            return "2A"
        return "2B"
    if cp[:2] == "97":
        # Outre-mer : le departement est sur 3 chiffres (971, 972, ...)
        return cp[:3]
    # Sinon les deux premiers chiffres donnent le departement
    return cp[:2]


# Méthode pour nettoyer un nom de ville : majuscules, accents, tirets, abréviations
def nettoyer_ville(ville):
    if pd.isna(ville):
        return ville
    # On met en majuscules
    v = ville.upper()
    # On enlève les accents (et on décompose les ligatures)
    v = v.replace("Œ", "OE").replace("Æ", "AE")
    v = "".join(c for c in unicodedata.normalize("NFD", v) if unicodedata.category(c) != "Mn")
    # On remplace les tirets et apostrophes par des espaces
    v = v.replace("-", " ").replace("'", " ").replace("’", " ")
    # On développe les abréviations ST et STE
    v = re.sub(r"\bST\b", "SAINT", v)
    v = re.sub(r"\bSTE\b", "SAINTE", v)
    # On enlève les espaces en trop
    return " ".join(v.split())


# Méthode pour nettoyer le DataFrame des prix d'une annee
def nettoyer_prix(df):
    df = df.copy()
    # On convertit les dates (le format change selon les annees)
    df["date"] = pd.to_datetime(df["date"], format="mixed")
    # On ne garde que les dates jusqu'au 31/08/2025 inclus
    # (on ajoute un jour pour ne pas perdre la journee du 31/08)
    fin = pd.Timestamp(DATE_FIN) + pd.Timedelta(days=1)
    df = df[df["date"] < fin]
    # On convertit les prix en euros par litre
    df["prix"] = convertir_prix(df["prix"])
    # On rejette les prix hors des bornes et on compte combien
    hors_bornes = (df["prix"] < PRIX_MIN) | (df["prix"] > PRIX_MAX) | df["prix"].isna()
    print(f"  {hors_bornes.sum()} prix rejetés (hors bornes ou invalides)")
    df = df[~hors_bornes]
    # On rejette les prix sans nom de carburant (balises prix sans attributs)
    sans_nom = df["carburant"].isna()
    print(f"  {sans_nom.sum()} prix sans nom de carburant rejetés")
    df = df[~sans_nom]
    return df


# Méthode pour nettoyer le DataFrame des stations d'une annee
def nettoyer_stations(df):
    df = df.copy()
    # On convertit les coordonnees en degres (elles sont multipliees par 100000)
    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce") / 100000
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce") / 100000
    # On met NaN quand la coordonnee est vide ou nulle
    df.loc[df["latitude"] == 0, "latitude"] = float("nan")
    df.loc[df["longitude"] == 0, "longitude"] = float("nan")
    # On nettoie les noms de villes (doublons : majuscules, accents, tirets, ST)
    df["ville"] = df["ville"].apply(nettoyer_ville)
    # On ajoute le departement a partir du code postal
    df["departement"] = df["cp"].apply(departement)
    return df
