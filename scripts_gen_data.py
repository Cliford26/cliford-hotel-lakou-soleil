import pandas as pd
import datetime

# ---- chambres.xlsx ----
chambres = pd.DataFrame([
    {"type_chambre": "Standard",        "description": "Chambre double avec salle de bain privee, climatisation et Wi-Fi.", "capacite": 2, "prix_nuit_htg": 4500,  "etage": "1-2", "equipements": "Climatisation, Wi-Fi, TV, Salle de bain privee"},
    {"type_chambre": "Confort",         "description": "Chambre spacieuse avec balcon et vue sur jardin.",                  "capacite": 2, "prix_nuit_htg": 6500,  "etage": "2-3", "equipements": "Climatisation, Wi-Fi, TV, Balcon, Mini-bar"},
    {"type_chambre": "Suite Junior",    "description": "Suite avec coin salon separe, ideale pour un sejour prolonge.",      "capacite": 3, "prix_nuit_htg": 9500,  "etage": "3",   "equipements": "Climatisation, Wi-Fi, TV, Coin salon, Mini-bar, Machine a cafe"},
    {"type_chambre": "Suite Familiale", "description": "Grande suite avec deux chambres communicantes, ideale en famille.", "capacite": 5, "prix_nuit_htg": 13000, "etage": "4",   "equipements": "Climatisation, Wi-Fi, 2 TV, Coin salon, Mini-bar, Vue mer"},
    {"type_chambre": "Vue Mer Deluxe",  "description": "Chambre haut de gamme avec vue panoramique sur la baie.",          "capacite": 2, "prix_nuit_htg": 11000, "etage": "5",   "equipements": "Climatisation, Wi-Fi, TV, Balcon prive, Vue mer, Peignoirs"},
])
chambres.to_excel("/home/claude/hotel-assistant/data/chambres.xlsx", index=False)

# ---- disponibilite.csv ----
today = datetime.date(2026, 12, 7)
rows = []
# availability pattern per room type over 30 days (some scarcity on purpose)
pattern = {
    "Standard":        [6,6,5,5,4,4,3,3,2,2,2,1,1,0,0,0,1,2,3,4,5,6,6,6,5,4,3,2,2,2],
    "Confort":         [3,3,3,2,2,2,1,1,1,0,0,0,0,1,1,2,2,2,3,3,3,2,2,1,1,0,0,1,2,3],
    "Suite Junior":    [2,2,1,1,1,0,0,0,0,0,1,1,2,2,2,1,1,0,0,0,1,1,2,2,2,1,1,0,0,0],
    "Suite Familiale": [1,1,1,0,0,0,0,1,1,1,0,0,0,0,1,1,1,0,0,0,0,1,1,1,0,0,0,0,1,1],
    "Vue Mer Deluxe":  [2,1,1,1,0,0,1,1,2,2,1,1,0,0,0,1,1,2,2,1,1,0,0,0,1,1,2,2,1,1],
}
for i in range(30):
    d = today + datetime.timedelta(days=i)
    for room, series in pattern.items():
        rows.append({"date": d.isoformat(), "type_chambre": room, "chambres_disponibles": series[i]})
pd.DataFrame(rows).to_csv("/home/claude/hotel-assistant/data/disponibilite.csv", index=False)

print("OK - fichiers generes")
print(chambres)
