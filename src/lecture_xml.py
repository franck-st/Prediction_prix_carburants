# Lecture des fichiers XML des prix, directement dans le zip et en flux
# (iterparse) pour ne pas charger tout le fichier en memoire
import zipfile
import xml.etree.ElementTree as ET

import pandas as pd


# Méthode pour lire les informations d'une station (balise pdv)
def lire_station(pdv):
    station = {
        "id_pdv": pdv.get("id"),
        "latitude": pdv.get("latitude"),
        "longitude": pdv.get("longitude"),
        "cp": pdv.get("cp"),
        "pop": pdv.get("pop"),
        "adresse": pdv.findtext("adresse"),
        "ville": pdv.findtext("ville"),
    }
    # On garde la liste des services de la station
    services = [s.text for s in pdv.findall("services/service")]
    station["services"] = ", ".join(services)
    station["nb_services"] = len(services)
    return station


# Méthode pour lire un prix (balise prix) en le rattachant a sa station
def lire_prix(pdv, p):
    return {
        "id_pdv": pdv.get("id"),
        "date": p.get("maj"),
        "carburant": p.get("nom"),
        "prix": p.get("valeur"),
    }


# Méthode pour lire une annee depuis son zip et renvoyer deux DataFrame :
# une ligne par station et une ligne par prix
def lire_annee(chemin_zip):
    stations = []
    prix = []
    with zipfile.ZipFile(chemin_zip) as z:
        nom_fichier = z.namelist()[0]
        with z.open(nom_fichier) as f:
            # On lit le XML element par element pour economiser la memoire
            for evenement, el in ET.iterparse(f, events=("end",)):
                if el.tag == "pdv":
                    stations.append(lire_station(el))
                    for p in el.findall("prix"):
                        prix.append(lire_prix(el, p))
                    # On vide l'element pour liberer la memoire
                    el.clear()
    print(f"{chemin_zip} : {len(stations)} stations, {len(prix)} prix")
    return pd.DataFrame(stations), pd.DataFrame(prix)
