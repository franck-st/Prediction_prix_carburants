# Tests de la moyenne hebdomadaire (src/series.py)
import os
import sys

import pandas as pd
import pytest

# On ajoute le dossier src au chemin pour importer les modules du projet
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from series import serie_hebdo


# Méthode pour construire un petit DataFrame de prix de test
# Station A : un prix chaque semaine, deux prix la première semaine
# Station B : deux prix puis plus rien (station fermee)
def faire_prix():
    donnees = [
        ("A", "2024-01-01", "Gazole", 1.50),
        ("A", "2024-01-03", "Gazole", 1.55),  # meme semaine, prix plus recent
        ("A", "2024-01-08", "Gazole", 1.60),
        ("A", "2024-01-15", "Gazole", 1.70),
        ("A", "2024-01-22", "Gazole", 1.80),
        ("A", "2024-01-29", "Gazole", 1.90),
        ("A", "2024-02-05", "Gazole", 2.00),
        ("A", "2024-02-12", "Gazole", 2.10),
        ("B", "2024-01-01", "Gazole", 2.00),
        ("B", "2024-01-08", "Gazole", 2.10),
        ("A", "2024-01-01", "E10", 1.90),  # autre carburant : doit etre ignore
    ]
    df = pd.DataFrame(donnees, columns=["id_pdv", "date", "carburant", "prix"])
    df["date"] = pd.to_datetime(df["date"])
    return df


# Méthode pour verifier que seul le dernier prix de la semaine compte
def test_dernier_prix_de_la_semaine():
    s = serie_hebdo(faire_prix(), "Gazole")
    # Semaine 1 : A vaut 1.55 (pas 1.50), B vaut 2.00 -> moyenne 1.775
    assert s.iloc[0] == pytest.approx(1.775)


# Méthode pour verifier que le report des prix est limite a 4 semaines
def test_report_limite_a_4_semaines():
    s = serie_hebdo(faire_prix(), "Gazole")
    # Semaine 6 : B est reporte depuis 4 semaines -> encore compte (2.00 + 2.10) / 2
    assert s.iloc[5] == pytest.approx(2.05)
    # Semaine 7 : B est absent depuis 5 semaines -> exclu, moyenne = prix de A seul
    assert s.iloc[6] == pytest.approx(2.10)


# Méthode pour verifier que les autres carburants sont ignores
def test_filtre_carburant():
    s = serie_hebdo(faire_prix(), "E10")
    # Une seule ligne E10 : une seule semaine, un seul prix
    assert len(s) == 1
    assert s.iloc[0] == pytest.approx(1.90)
