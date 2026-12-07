"""
conversation.py
----------------
Orchestrateur : construit le contexte, appelle le LLM, execute les tools
demandes par le modele, et renvoie une reponse textuelle finale.

Gere proprement les erreurs demandees par le cahier des charges :
- cle API absente
- API temporairement indisponible / erreur reseau
- erreur du modele
Dans tous les cas, l'utilisateur recoit un message clair, jamais une
trace Python brute.
"""

import json
import time
import traceback

import config
from prompts import SYSTEM_PROMPT, FICHE_SERVICES_HEADER
from tools import TOOLS_SCHEMA, TOOLS_IMPL, lire_services

MESSAGE_ERREUR_TECHNIQUE = (
    "Une erreur technique empeche momentanement l'acces au service. Veuillez reessayer dans quelques instants."
)


def _get_client():
    """Cree le client OpenAI (ou leve une erreur explicite si indisponible)."""
    if not config.API_KEY:
        raise RuntimeError("CLE_API_ABSENTE")

    from openai import OpenAI  # import local : evite un crash au chargement du module si le paquet manque

    if config.BASE_URL:
        return OpenAI(api_key=config.API_KEY, base_url=config.BASE_URL)
    return OpenAI(api_key=config.API_KEY)


def _build_system_message() -> dict:
    contenu = SYSTEM_PROMPT + FICHE_SERVICES_HEADER + lire_services()
    return {"role": "system", "content": contenu}


def generer_reponse(historique_messages: list[dict], question: str) -> dict:
    """
    Args:
        historique_messages: liste de messages {"role": "user"/"assistant", "content": str}
                            representant la conversation precedente (sans le system prompt).
        question: nouveau message de l'utilisateur.

    Returns:
        dict avec:
          - "reponse": texte a afficher a l'utilisateur
          - "tools_utilises": liste des noms d'outils appeles (peut etre vide)
          - "temps_reponse": duree en secondes
          - "erreur": True/False
    """
    debut = time.perf_counter()
    tools_utilises: list[str] = []

    question = (question or "").strip()
    if not question:
        return {
            "reponse": "Je n'ai pas recu de question. Pouvez-vous reformuler votre demande ?",
            "tools_utilises": tools_utilises,
            "temps_reponse": round(time.perf_counter() - debut, 3),
            "erreur": False,
        }

    try:
        client = _get_client()
    except RuntimeError:
        return {
            "reponse": "La cle API n'est pas configuree pour le moment. Merci de contacter l'administrateur du site.",
            "tools_utilises": tools_utilises,
            "temps_reponse": round(time.perf_counter() - debut, 3),
            "erreur": True,
        }
    except Exception:
        traceback.print_exc()
        return {
            "reponse": MESSAGE_ERREUR_TECHNIQUE,
            "tools_utilises": tools_utilises,
            "temps_reponse": round(time.perf_counter() - debut, 3),
            "erreur": True,
        }

    historique_propre = [
        {"role": m["role"], "content": m["content"]}
        for m in historique_messages
        if isinstance(m, dict) and m.get("role") in ("user", "assistant") and "content" in m
    ]
    messages = [_build_system_message()] + historique_propre + [{"role": "user", "content": question}]

    try:
        for _ in range(config.MAX_TOOL_ITERATIONS):
            completion = client.chat.completions.create(
                model=config.MODEL_NAME,
                messages=messages,
                tools=TOOLS_SCHEMA,
                tool_choice="auto",
                temperature=config.TEMPERATURE,
            )
            message = completion.choices[0].message

            if not message.tool_calls:
                texte = (message.content or "").strip()
                if not texte:
                    texte = "Desole, je n'ai pas pu formuler de reponse. Pouvez-vous reformuler votre question ?"
                return {
                    "reponse": texte,
                    "tools_utilises": tools_utilises,
                    "temps_reponse": round(time.perf_counter() - debut, 3),
                    "erreur": False,
                }

            # Le modele demande d'appeler un ou plusieurs outils
            assistant_msg = {
                "role": "assistant",
                "content": message.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in message.tool_calls
                ],
            }
            messages.append(assistant_msg)

            for tool_call in message.tool_calls:
                nom_outil = tool_call.function.name
                try:
                    arguments = json.loads(tool_call.function.arguments or "{}")
                except json.JSONDecodeError:
                    arguments = {}

                if not isinstance(arguments, dict):
                    arguments = {}

                fonction = TOOLS_IMPL.get(nom_outil)
                if fonction is None:
                    resultat = {"erreur": f"outil inconnu: {nom_outil}"}
                else:
                    try:
                        resultat = fonction(**arguments)
                    except Exception as e:
                        resultat = {"erreur": f"echec de l'outil {nom_outil}: {e}"}

                tools_utilises.append(nom_outil)
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(resultat, ensure_ascii=False),
                })

        # Trop d'iterations d'outils : on s'arrete proprement
        return {
            "reponse": "Je n'arrive pas a obtenir une reponse complete pour le moment. "
                       "Pouvez-vous preciser votre demande ?",
            "tools_utilises": tools_utilises,
            "temps_reponse": round(time.perf_counter() - debut, 3),
            "erreur": False,
        }

    except Exception:
        traceback.print_exc()  # trace technique cote serveur uniquement
        return {
            "reponse": MESSAGE_ERREUR_TECHNIQUE,
            "tools_utilises": tools_utilises,
            "temps_reponse": round(time.perf_counter() - debut, 3),
            "erreur": True,
        }