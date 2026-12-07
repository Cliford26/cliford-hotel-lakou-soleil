"""
tools.py
---------
Fonctions "outils" (tools) que le LLM peut appeler pour repondre a des
questions precises sur l'Hotel Lakou Soleil, en s'appuyant sur les
fichiers metier reels (pas de donnees inventees).

Chaque fonction :
  - lit les fichiers dans data/ a chaque appel (donnees toujours a jour) ;
  - ne leve jamais d'exception vers l'appelant : en cas de probleme elle
    renvoie un dict {"erreur": "..."} exploitable par l'orchestrateur et
    par le LLM pour formuler une reponse honnete a l'utilisateur ;
  - renvoie des dictionnaires simples (serialisables en JSON) pour pouvoir
    etre injectee telle quelle dans le message "tool" de la conversation.
"""

from __future__ import annotations
import os
import datetime
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
CHAMBRES_PATH = os.path.join(DATA_DIR, "chambres.xlsx")
DISPONIBILITE_PATH = os.path.join(DATA_DIR, "disponibilite.csv")
SERVICES_PATH = os.path.join(DATA_DIR, "services.txt")


def _charger_chambres() -> pd.DataFrame:
    if not os.path.isfile(CHAMBRES_PATH):
        raise FileNotFoundError(f"Fichier metier introuvable : {CHAMBRES_PATH}")
    return pd.read_excel(CHAMBRES_PATH)


def _charger_disponibilite() -> pd.DataFrame:
    if not os.path.isfile(DISPONIBILITE_PATH):
        raise FileNotFoundError(f"Fichier metier introuvable : {DISPONIBILITE_PATH}")
    df = pd.read_csv(DISPONIBILITE_PATH)
    df["date"] = pd.to_datetime(df["date"]).dt.date
    return df


def rechercher_chambre(type_chambre: str | None = None,
                        capacite_min: int | None = None,
                        budget_max: float | None = None) -> dict:
    """
    Recherche les chambres correspondant a des criteres (tous optionnels).

    Args:
        type_chambre: nom exact ou partiel du type de chambre (ex: "suite").
        capacite_min: nombre minimum de personnes que la chambre doit accueillir.
        budget_max: prix maximum par nuit, en gourdes (HTG).

    Returns:
        dict avec la liste des chambres correspondantes, ou un message
        explicite si aucune chambre ne correspond.
    """
    try:
        df = _charger_chambres()
    except FileNotFoundError as e:
        return {"erreur": str(e)}

    resultat = df.copy()

    if type_chambre:
        resultat = resultat[resultat["type_chambre"].str.contains(type_chambre, case=False, na=False)]

    if capacite_min is not None:
        resultat = resultat[resultat["capacite"] >= capacite_min]

    if budget_max is not None:
        resultat = resultat[resultat["prix_nuit_htg"] <= budget_max]

    if resultat.empty:
        return {
            "resultats": [],
            "message": "Aucune chambre ne correspond a ces criteres dans nos donnees actuelles.",
        }

    return {"resultats": resultat.to_dict(orient="records")}


def verifier_disponibilite(type_chambre: str, date: str) -> dict:
    """
    Verifie le nombre de chambres disponibles d'un type donne, a une date donnee.

    Args:
        type_chambre: nom exact du type de chambre (ex: "Standard", "Suite Junior").
        date: date au format AAAA-MM-JJ.

    Returns:
        dict indiquant le nombre de chambres disponibles, ou une erreur
        explicite si la date est hors de la plage couverte par nos donnees
        ou si le type de chambre est inconnu.
    """
    try:
        chambres = _charger_chambres()
        dispo = _charger_disponibilite()
    except FileNotFoundError as e:
        return {"erreur": str(e)}

    types_connus = chambres["type_chambre"].tolist()
    correspondances = [t for t in types_connus if t.lower() == type_chambre.strip().lower()]
    if not correspondances:
        return {
            "erreur": "type_chambre inconnu dans nos donnees",
            "types_disponibles": types_connus,
        }
    type_exact = correspondances[0]

    try:
        d = datetime.date.fromisoformat(date.strip())
    except ValueError:
        return {"erreur": "format de date invalide, attendu AAAA-MM-JJ"}

    dates_connues = dispo["date"]
    if d < dates_connues.min() or d > dates_connues.max():
        return {
            "erreur": "date hors de la plage couverte par nos donnees de disponibilite",
            "plage_disponible": f"{dates_connues.min().isoformat()} a {dates_connues.max().isoformat()}",
        }

    ligne = dispo[(dispo["type_chambre"] == type_exact) & (dispo["date"] == d)]
    if ligne.empty:
        return {"erreur": "aucune donnee de disponibilite pour cette combinaison type/date"}

    nb = int(ligne.iloc[0]["chambres_disponibles"])
    return {
        "type_chambre": type_exact,
        "date": d.isoformat(),
        "chambres_disponibles": nb,
        "disponible": nb > 0,
    }


def calculer_tarif(type_chambre: str, nombre_nuits: int, avec_animal: bool = False) -> dict:
    """
    Calcule le tarif total d'un sejour pour un type de chambre donne.

    Args:
        type_chambre: nom exact du type de chambre.
        nombre_nuits: nombre de nuits du sejour (entier positif).
        avec_animal: True si le client souhaite venir avec un animal de
            compagnie (supplement applicable uniquement en Suite Familiale,
            selon la fiche services).

    Returns:
        dict avec le detail du calcul, ou une erreur explicite si le type
        de chambre est inconnu ou si nombre_nuits est invalide.
    """
    try:
        chambres = _charger_chambres()
    except FileNotFoundError as e:
        return {"erreur": str(e)}

    if not isinstance(nombre_nuits, (int, float)) or nombre_nuits <= 0:
        return {"erreur": "nombre_nuits doit etre un entier positif"}
    nombre_nuits = int(nombre_nuits)

    types_connus = chambres["type_chambre"].tolist()
    correspondances = chambres[chambres["type_chambre"].str.lower() == type_chambre.strip().lower()]
    if correspondances.empty:
        return {
            "erreur": "type_chambre inconnu dans nos donnees",
            "types_disponibles": types_connus,
        }

    ligne = correspondances.iloc[0]
    prix_nuit = float(ligne["prix_nuit_htg"])
    sous_total = prix_nuit * nombre_nuits

    supplement_animal = 0.0
    if avec_animal:
        if ligne["type_chambre"] == "Suite Familiale":
            supplement_animal = 1000.0 * nombre_nuits
        else:
            return {
                "erreur": "les animaux de compagnie ne sont acceptes que dans les Suites Familiales "
                          "selon la fiche services ; ce type de chambre ne peut pas accueillir d'animal",
            }

    total = sous_total + supplement_animal
    return {
        "type_chambre": ligne["type_chambre"],
        "prix_nuit_htg": prix_nuit,
        "nombre_nuits": nombre_nuits,
        "sous_total_htg": sous_total,
        "supplement_animal_htg": supplement_animal,
        "total_htg": total,
    }


# Definitions au format "function calling" OpenAI, utilisees par app.py
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "rechercher_chambre",
            "description": "Recherche les chambres de l'hotel correspondant a des criteres "
                            "(type, capacite minimale, budget maximum par nuit). "
                            "A utiliser des que le client demande quelles chambres existent, "
                            "ou cherche une chambre selon un besoin (budget, nombre de personnes).",
            "parameters": {
                "type": "object",
                "properties": {
                    "type_chambre": {"type": "string", "description": "Type ou mot-cle du type de chambre recherche (optionnel)."},
                    "capacite_min": {"type": "integer", "description": "Nombre minimum de personnes a loger (optionnel)."},
                    "budget_max": {"type": "number", "description": "Budget maximum par nuit en gourdes HTG (optionnel)."},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "verifier_disponibilite",
            "description": "Verifie si un type de chambre precis est disponible a une date precise. "
                            "A utiliser des que le client demande une disponibilite pour une date donnee.",
            "parameters": {
                "type": "object",
                "properties": {
                    "type_chambre": {"type": "string", "description": "Type exact de chambre, ex: Standard, Confort, Suite Junior, Suite Familiale, Vue Mer Deluxe."},
                    "date": {"type": "string", "description": "Date au format AAAA-MM-JJ."},
                },
                "required": ["type_chambre", "date"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculer_tarif",
            "description": "Calcule le prix total d'un sejour pour un type de chambre et un nombre de nuits donnes. "
                            "A utiliser des que le client demande un prix, un devis ou un total pour un sejour.",
            "parameters": {
                "type": "object",
                "properties": {
                    "type_chambre": {"type": "string", "description": "Type exact de chambre."},
                    "nombre_nuits": {"type": "integer", "description": "Nombre de nuits du sejour."},
                    "avec_animal": {"type": "boolean", "description": "True si le client vient avec un animal de compagnie."},
                },
                "required": ["type_chambre", "nombre_nuits"],
            },
        },
    },
]

TOOLS_IMPL = {
    "rechercher_chambre": rechercher_chambre,
    "verifier_disponibilite": verifier_disponibilite,
    "calculer_tarif": calculer_tarif,
}


def lire_services(mot_cle: str | None = None) -> str:
    """Lit le fichier services.txt (ressource documentaire, pas un tool LLM)."""
    if not os.path.isfile(SERVICES_PATH):
        return "Fichier metier introuvable : services.txt"
    with open(SERVICES_PATH, "r", encoding="utf-8") as f:
        contenu = f.read()
    return contenu
