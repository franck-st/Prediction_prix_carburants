# Application Streamlit pour visualiser les résultats du projet
# Lancer avec : streamlit run Application/app.py
import os

import pandas as pd
import plotly.express as px
import streamlit as st

# Dossier des agrégats (à côté de ce fichier)
DOSSIER = os.path.join(os.path.dirname(__file__), "agregats")


# Méthode pour charger les séries nationales
# mtime = date de modification du fichier : si le fichier change, le cache est invalidé
@st.cache_data
def charger_series(chemin, mtime):
    df = pd.read_csv(chemin, parse_dates=["semaine"])
    df["semaine"] = df["semaine"].dt.normalize()
    return df


# Méthode pour charger les prix par département
@st.cache_data
def charger_departements(chemin, mtime):
    # dtype str pour garder le zéro des codes (« 01 ») et les codes 2A/2B
    df = pd.read_csv(chemin, index_col=0, dtype={"departement": str})
    return df


# Méthode pour charger la prévision à 4 semaines
@st.cache_data
def charger_prevision(chemin, mtime):
    df = pd.read_csv(chemin, index_col=0, parse_dates=True)
    df.index = df.index.normalize()
    df.index.name = "semaine"
    return df


# Méthode pour trier les départements : 2A et 2B se placent après le 19
def cle_departement(code):
    if code in ("2A", "2B"):
        return "19" + code
    return code


st.title("Prix des carburants en France")
st.write("Projet de L3 informatique — données du 01/01/2007 au 31/08/2025")

onglet1, onglet2, onglet3 = st.tabs(["Évolution", "Stations par département", "Prévision à 4 semaines"])

with onglet1:
    st.header("Évolution des prix moyens nationaux")
    chemin = os.path.join(DOSSIER, "series_nationales.csv")
    series = charger_series(chemin, os.path.getmtime(chemin))
    carburant = st.selectbox("Carburant", ["Gazole", "E10"])
    fig = px.line(series, x="semaine", y=carburant,
                  labels={"semaine": "Semaine", carburant: "Prix (€/L)"},
                  title=f"Prix moyen national du {carburant}")
    st.plotly_chart(fig)

with onglet2:
    st.header("Stations par département")
    chemin = os.path.join(DOSSIER, "prix_departements.csv")
    deps = charger_departements(chemin, os.path.getmtime(chemin))
    choix = st.selectbox("Département", ["Tous"] + sorted(deps.index.tolist(), key=cle_departement))
    if choix == "Tous":
        vue = deps
    else:
        vue = deps.loc[[choix]]
    fig = px.bar(vue, x=vue.index, y="prix_moyen",
                 labels={"index": "Département", "prix_moyen": "Prix moyen (€/L)"},
                 title="Prix moyen du gazole par département (09/2024 - 08/2025)")
    st.plotly_chart(fig)
    st.dataframe(vue)

with onglet3:
    st.header("Prévision à 4 semaines (gazole)")
    chemin = os.path.join(DOSSIER, "prevision_4semaines.csv")
    prev = charger_prevision(chemin, os.path.getmtime(chemin))
    fig = px.line(prev, x=prev.index, y=["prix_reel", "prix_prevu"],
                  labels={"index": "Semaine", "value": "Prix (€/L)", "variable": "Série"},
                  title="Prix réel contre prix prévu à 4 semaines (52 dernières semaines)")
    st.plotly_chart(fig)
    mae = (prev["prix_reel"] - prev["prix_prevu"]).abs().mean() * 100
    st.write(f"Modèle : régression linéaire sur la variation à 4 semaines. "
             f"Erreur moyenne (MAE) : {round(mae, 2)} centimes/L sur les 52 semaines de test.")
