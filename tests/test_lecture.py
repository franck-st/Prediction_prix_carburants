# Tests de la lecture des XML : on construit un mini XML dans un zip temporaire
import os
import sys
import zipfile

# On ajoute le dossier src au chemin pour importer les modules du projet
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from lecture_xml import lire_annee

# Mini XML avec deux stations, dans les deux formats de date connus
XML_MINI = """<?xml version="1.0" encoding="ISO-8859-1"?>
<pdv_liste>
<pdv id="1" latitude="4620114" longitude="519791" cp="01000" pop="R">
  <adresse>ROUTE NATIONALE</adresse>
  <ville>SAINT-DENIS</ville>
  <services>
    <service>Automate CB</service>
    <service>Station de gonflage</service>
  </services>
  <prix nom="Gazole" id="1" maj="2007-01-04 18:43:38" valeur="999"/>
  <prix nom="SP95" id="2" maj="2007-01-04 18:43:38" valeur="1.529"/>
</pdv>
<pdv id="2" latitude="" longitude="" cp="20200" pop="A">
  <adresse>AVENUE DE LA GARE</adresse>
  <ville>BASTIA</ville>
  <prix nom="Gazole" id="1" maj="2022-01-03T08:44:18" valeur="1.572"/>
</pdv>
</pdv_liste>
"""


# Méthode pour ecrire le mini XML dans un zip temporaire
def faire_zip(tmp_path):
    chemin = tmp_path / "mini.zip"
    with zipfile.ZipFile(chemin, "w") as z:
        z.writestr("PrixCarburants_annuel_mini.xml", XML_MINI.encode("iso-8859-1"))
    return chemin


# Méthode pour verifier que les stations sont bien lues
def test_lire_stations(tmp_path):
    stations, prix = lire_annee(faire_zip(tmp_path))
    assert len(stations) == 2
    assert stations.loc[0, "id_pdv"] == "1"
    assert stations.loc[0, "ville"] == "SAINT-DENIS"
    assert stations.loc[0, "cp"] == "01000"
    assert stations.loc[0, "nb_services"] == 2
    assert stations.loc[1, "pop"] == "A"


# Méthode pour verifier que les prix sont bien lus et rattaches a leur station
def test_lire_prix(tmp_path):
    stations, prix = lire_annee(faire_zip(tmp_path))
    assert len(prix) == 3
    assert list(prix["id_pdv"]) == ["1", "1", "2"]
    assert set(prix["carburant"]) == {"Gazole", "SP95"}
    # On garde les valeurs brutes, le nettoyage se fait ensuite
    assert prix.loc[0, "prix"] == "999"
    assert prix.loc[2, "date"] == "2022-01-03T08:44:18"
