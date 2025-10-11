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


st.title("Prix des carburants en France")
st.write("Projet de L3 informatique — données du 01/01/2007 au 31/08/2025")

series = charger_series()

st.header("Évolution des prix moyens nationaux")
carburant = st.selectbox("Carburant", ["Gazole", "E10"])
fig = px.line(series, x="semaine", y=carburant,
              labels={"semaine": "Semaine", carburant: "Prix (€/L)"},
              title=f"Prix moyen national du {carburant}")
st.plotly_chart(fig)
