"""
config.py
---------
Configuration centrale de l'assistant : identite, nom du business, et
parametres du modele de langage (fournisseur, modele, cle API).

Le fournisseur de LLM est choisi via la variable d'environnement
MODEL_PROVIDER ("openai" ou "hf"). Dans les deux cas on utilise le client
Python "openai" standard : Hugging Face expose depuis 2024 un endpoint
compatible OpenAI ("router.huggingface.co/v1"), ce qui permet de garder
une seule implementation d'appel au modele et de comparer facilement
deux fournisseurs/modeles (voir section "Comparaison de modeles" du
rapport).

Aucune cle API n'est ecrite en dur ici : tout passe par les variables
d'environnement / les "Secrets" du Hugging Face Space.
"""

import os

ASSISTANT_PRENOM = "Cliford"
NOM_HOTEL = "Hotel Lakou Soleil"
ASSISTANT_NOM_COMPLET = f"{ASSISTANT_PRENOM}, l'assistant virtuel de l'{NOM_HOTEL}"

MESSAGE_ACCUEIL = (
    f"Bonjour, je suis {ASSISTANT_PRENOM}, l'assistant virtuel de l'{NOM_HOTEL}. "
    "Je peux vous renseigner sur nos chambres, nos tarifs, nos disponibilites et nos services. "
    "Comment puis-je vous aider aujourd'hui ?"
)

MODEL_PROVIDER = os.environ.get("MODEL_PROVIDER", "openai").strip().lower()

if MODEL_PROVIDER == "hf":
    API_KEY = os.environ.get("HF_TOKEN", "")
    BASE_URL = "https://router.huggingface.co/v1"
    MODEL_NAME = os.environ.get("HF_MODEL", "meta-llama/Llama-3.1-8B-Instruct")
elif MODEL_PROVIDER == "groq":
    API_KEY = os.environ.get("GROQ_API_KEY", "")
    BASE_URL = "https://api.groq.com/openai/v1"
    MODEL_NAME = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
else:
    API_KEY = os.environ.get("OPENAI_API_KEY", "")
    BASE_URL = None  # client OpenAI par defaut
    MODEL_NAME = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

MAX_TOOL_ITERATIONS = 4  # garde-fou anti boucle infinie d'appels d'outils
TEMPERATURE = 0.3        # peu de creativite : on privilegie des reponses factuelles

LOGS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
JOURNAL_PATH = os.path.join(LOGS_DIR, "journalisation.csv")
SATISFACTION_PATH = os.path.join(LOGS_DIR, "satisfaction.csv")

