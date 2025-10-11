# Application Streamlit pour visualiser les résultats du projet
# Lancer avec : streamlit run Application/app.py
import os

import pandas as pd
import plotly.express as px
import streamlit as st

# Dossier des agrégats (à côté de ce fichier)
DOSSIER = os.path.join(os.path.dirname(__file__), "agregats")


# Méthode pour charger les séries nationales (résultat mis en cache)
@st.cache_data
def charger_series():
    chemin = os.path.join(DOSSIER, "series_nationales.csv")
    df = pd.read_csv(chemin, parse_dates=["semaine"])
    df["semaine"] = df["semaine"].dt.normalize()
    return df


# Méthode pour charger les prix par département (résultat mis en cache)
@st.cache_data
def charger_departements():
    chemin = os.path.join(DOSSIER, "prix_departements.csv")
    # dtype str pour garder le zéro des codes (« 01 ») et les codes 2A/2B
    df = pd.read_csv(chemin, index_col=0, dtype={"departement": str})
    return df


st.title("Prix des carburants en France")
st.write("Projet de L3 informatique — données du 01/01/2007 au 31/08/2025")

onglet1, onglet2 = st.tabs(["Évolution", "Stations par département"])

with onglet1:
    st.header("Évolution des prix moyens nationaux")
    series = charger_series()
    carburant = st.selectbox("Carburant", ["Gazole", "E10"])
    fig = px.line(series, x="semaine", y=carburant,
                  labels={"semaine": "Semaine", carburant: "Prix (€/L)"},
                  title=f"Prix moyen national du {carburant}")
    st.plotly_chart(fig)

with onglet2:
    st.header("Stations par département")
    deps = charger_departements()
    choix = st.selectbox("Département", ["Tous"] + sorted(deps.index.tolist()))
    if choix == "Tous":
        vue = deps
    else:
        vue = deps.loc[[choix]]
    fig = px.bar(vue, x=vue.index, y="prix_moyen",
                 labels={"index": "Département", "prix_moyen": "Prix moyen (€/L)"},
                 title="Prix moyen du gazole par département (09/2024 - 08/2025)")
    st.plotly_chart(fig)
    st.dataframe(vue)
