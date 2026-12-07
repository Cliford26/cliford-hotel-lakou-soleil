"""
journalisation.py
-------------------
Journalisation minimale (section 17 du cahier des charges) et suivi de
satisfaction (section 9), dans deux fichiers CSV distincts sous logs/.
Aucune information sensible (cle API, mot de passe) n'est jamais ecrite.
"""

import csv
import os
import datetime

import config

_JOURNAL_FIELDS = ["timestamp", "question", "tool_utilise", "temps_reponse", "satisfaction"]
_SATISFACTION_FIELDS = ["date", "question", "reponse", "satisfaction", "commentaire"]


def _assurer_fichier(path: str, fields: list[str]) -> None:
    os.makedirs(config.LOGS_DIR, exist_ok=True)
    if not os.path.isfile(path):
        with open(path, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=fields).writeheader()


def ajouter_entree_journal(question: str, tools_utilises: list[str], temps_reponse: float) -> int:
    """Ajoute une ligne au journal technique et renvoie son numero de ligne (0-indexe, hors en-tete)."""
    _assurer_fichier(config.JOURNAL_PATH, _JOURNAL_FIELDS)
    with open(config.JOURNAL_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=_JOURNAL_FIELDS)
        writer.writerow({
            "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
            "question": question,
            "tool_utilise": ",".join(tools_utilises) if tools_utilises else "aucun",
            "temps_reponse": temps_reponse,
            "satisfaction": "",
        })
    with open(config.JOURNAL_PATH, "r", encoding="utf-8") as f:
        nb_lignes = sum(1 for _ in f) - 1  # -1 pour l'en-tete
    return nb_lignes - 1  # index de la ligne qu'on vient d'ecrire


def mettre_a_jour_satisfaction_journal(index_ligne: int, satisfaction: str) -> None:
    """Met a jour la colonne satisfaction de la ligne donnee dans le journal technique."""
    if not os.path.isfile(config.JOURNAL_PATH):
        return
    with open(config.JOURNAL_PATH, "r", encoding="utf-8") as f:
        lignes = list(csv.DictReader(f))
    if 0 <= index_ligne < len(lignes):
        lignes[index_ligne]["satisfaction"] = satisfaction
    with open(config.JOURNAL_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=_JOURNAL_FIELDS)
        writer.writeheader()
        writer.writerows(lignes)


def ajouter_entree_satisfaction(question: str, reponse: str, satisfaction: str, commentaire: str = "") -> None:
    """Ajoute une ligne au suivi de satisfaction client (section 9)."""
    _assurer_fichier(config.SATISFACTION_PATH, _SATISFACTION_FIELDS)
    with open(config.SATISFACTION_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=_SATISFACTION_FIELDS)
        writer.writerow({
            "date": datetime.datetime.now().isoformat(timespec="seconds"),
            "question": question,
            "reponse": reponse,
            "satisfaction": satisfaction,
            "commentaire": commentaire,
        })
