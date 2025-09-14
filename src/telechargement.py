# Script pour telecharger les donnees du projet :
# les prix des carburants (site du gouvernement) et le Brent + euro/dollar (FRED)
import os
import urllib.request

# Dossier ou on range les fichiers telecharges (non versionne)
DOSSIER = "Donnees/brutes"

# Annees disponibles sur donnees.roulez-eco.fr
ANNEES = range(2007, 2026)

URL_PRIX = "https://donnees.roulez-eco.fr/opendata/annee/{}"
URL_BRENT = ("https://fred.stlouisfed.org/graph/fredgraph.csv"
             "?id=DCOILBRENTEU&cosd=2007-01-01&coed=2025-08-31")
URL_EURUSD = ("https://fred.stlouisfed.org/graph/fredgraph.csv"
              "?id=DEXUSEU&cosd=2007-01-01&coed=2025-08-31")


# Méthode pour télécharger un fichier s'il n'existe pas déjà
def telecharger(url, chemin):
    if os.path.exists(chemin):
        print("Déjà présent :", chemin)
        return
    print("Téléchargement de", url)
    urllib.request.urlretrieve(url, chemin)
    print("  ->", chemin, "(", os.path.getsize(chemin) // 1024, "Ko )")


# Méthode pour télécharger les prix de toutes les années, une par une
def telecharger_prix():
    os.makedirs(DOSSIER, exist_ok=True)
    for annee in ANNEES:
        chemin = f"{DOSSIER}/PrixCarburants_annuel_{annee}.zip"
        telecharger(URL_PRIX.format(annee), chemin)


# Méthode pour télécharger le Brent et le taux euro/dollar
def telecharger_cours():
    os.makedirs(DOSSIER, exist_ok=True)
    telecharger(URL_BRENT, f"{DOSSIER}/brent.csv")
    telecharger(URL_EURUSD, f"{DOSSIER}/eurusd.csv")


if __name__ == "__main__":
    telecharger_prix()
    telecharger_cours()
    print("Téléchargement terminé.")
