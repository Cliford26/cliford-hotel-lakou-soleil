"""
app.py
------
Interface Gradio de l'assistant IA metier "Cliford, l'assistant virtuel
de l'Hotel Lakou Soleil".

Lancement local :
    python app.py
Deploiement : voir README.md (Hugging Face Spaces).
"""

import gradio as gr

import config
from conversation import generer_reponse
from journalisation import (
    ajouter_entree_journal,
    mettre_a_jour_satisfaction_journal,
    ajouter_entree_satisfaction,
)

CSS = """
#entete {text-align: center; padding: 8px 0 4px 0;}
#entete h1 {margin-bottom: 0; color: #1f5c52;}
#entete p {color: #555; margin-top: 2px;}
#satisfaction-row {justify-content: center;}
footer {display: none !important;}
"""

EXEMPLES_QUESTIONS = [
    "Quelles chambres avez-vous pour 2 personnes a moins de 7000 HTG la nuit ?",
    "Avez-vous une Suite Junior disponible le 2026-12-20 ?",
    "Quel est le tarif pour une Suite Familiale pendant 4 nuits avec un animal ?",
    "A quelle heure est le petit-dejeuner ?",
    "Quelle est votre politique d'annulation ?",
]


def _historique_pour_api(messages: list[dict]) -> list[dict]:
    """Ne garde que role/content, pour l'envoyer tel quel au LLM."""
    return [{"role": m["role"], "content": m["content"]} for m in messages
            if m.get("role") in ("user", "assistant") and m.get("content")]


def repondre(message: str, chat_history: list[dict], etat: dict):
    chat_history = list(chat_history or [])
    if not message or not message.strip():
        chat_history.append({"role": "assistant",
                              "content": "Je n'ai pas recu de question. Pouvez-vous reformuler votre demande ?"})
        return chat_history, "", etat, gr.update(visible=False)

    chat_history.append({"role": "user", "content": message})

    historique_api = _historique_pour_api(chat_history[:-1])
    resultat = generer_reponse(historique_api, message)

    chat_history.append({"role": "assistant", "content": resultat["reponse"]})

    index_log = ajouter_entree_journal(
        question=message,
        tools_utilises=resultat["tools_utilises"],
        temps_reponse=resultat["temps_reponse"],
    )

    etat = dict(etat or {})
    etat["derniere_question"] = message
    etat["derniere_reponse"] = resultat["reponse"]
    etat["dernier_index_log"] = index_log

    # On propose la question de satisfaction apres chaque reponse reussie (pas apres une erreur)
    afficher_satisfaction = not resultat.get("erreur", False)

    return chat_history, "", etat, gr.update(visible=afficher_satisfaction)


def reinitialiser():
    accueil = [{"role": "assistant", "content": config.MESSAGE_ACCUEIL}]
    return accueil, {}, gr.update(visible=False), gr.update(visible=False), ""


def satisfait(chat_history: list[dict], etat: dict):
    etat = dict(etat or {})
    q = etat.get("derniere_question", "")
    r = etat.get("derniere_reponse", "")
    index_log = etat.get("dernier_index_log")

    ajouter_entree_satisfaction(question=q, reponse=r, satisfaction="Oui", commentaire="")
    if index_log is not None:
        mettre_a_jour_satisfaction_journal(index_log, "Oui")

    chat_history = list(chat_history or [])
    chat_history.append({"role": "assistant",
                          "content": "Merci pour votre retour ! N'hesitez pas si vous avez une autre question. "
                                     "Excellent sejour a l'Hotel Lakou Soleil !"})
    return chat_history, gr.update(visible=False), gr.update(visible=False)


def pas_satisfait():
    return gr.update(visible=True)


def envoyer_amelioration(commentaire: str, chat_history: list[dict], etat: dict):
    etat = dict(etat or {})
    q = etat.get("derniere_question", "")
    r = etat.get("derniere_reponse", "")
    index_log = etat.get("dernier_index_log")

    ajouter_entree_satisfaction(question=q, reponse=r, satisfaction="Non", commentaire=commentaire or "")
    if index_log is not None:
        mettre_a_jour_satisfaction_journal(index_log, "Non")

    chat_history = list(chat_history or [])
    demande_amelioree = (
        f"(Le client n'etait pas satisfait de ta reponse precedente. "
        f"Ce qu'il souhaite ameliorer : {commentaire or 'non precise'}. "
        f"Reponds a nouveau a sa demande initiale (\"{q}\") en tenant compte de ce retour.)"
    )
    historique_api = _historique_pour_api(chat_history)
    resultat = generer_reponse(historique_api, demande_amelioree)

    chat_history.append({"role": "assistant", "content": resultat["reponse"]})
    ajouter_entree_journal(
        question=f"[amelioration suite a retour negatif] {q}",
        tools_utilises=resultat["tools_utilises"],
        temps_reponse=resultat["temps_reponse"],
    )

    etat["derniere_reponse"] = resultat["reponse"]
    return chat_history, gr.update(visible=False), "", etat


with gr.Blocks(css=CSS, title=config.ASSISTANT_NOM_COMPLET, theme=gr.themes.Soft(primary_hue="teal")) as demo:
    with gr.Column(elem_id="entete"):
        gr.Markdown(f"# \U0001F3E8 {config.NOM_HOTEL}")
        gr.Markdown(f"**{config.ASSISTANT_PRENOM}**, votre assistant virtuel - chambres, tarifs, disponibilites et services")

    etat_session = gr.State({})

    chatbot = gr.Chatbot(
        value=[{"role": "assistant", "content": config.MESSAGE_ACCUEIL}],
        type="messages",
        height=460,
        avatar_images=(None, None),
        label=None,
        show_label=False,
    )

    with gr.Row():
        entree = gr.Textbox(
            placeholder="Ecrivez votre question ici... (ex: Avez-vous une chambre pour 2 personnes ce week-end ?)",
            show_label=False,
            scale=5,
        )
        bouton_envoyer = gr.Button("Envoyer", variant="primary", scale=1)
    bouton_reset = gr.Button("Reinitialiser la conversation", size="sm")

    with gr.Row(visible=False, elem_id="satisfaction-row") as ligne_satisfaction:
        gr.Markdown("Cette reponse vous convient-elle ?")
        bouton_oui = gr.Button("\U0001F44D Satisfait(e)", size="sm")
        bouton_non = gr.Button("\U0001F44E Pas satisfait(e)", size="sm")

    with gr.Row(visible=False) as ligne_amelioration:
        commentaire_box = gr.Textbox(
            placeholder="Qu'est-ce qui pourrait etre ameliore ?", show_label=False, scale=4
        )
        bouton_envoyer_amelioration = gr.Button("Envoyer", scale=1)

    gr.Examples(examples=EXEMPLES_QUESTIONS, inputs=entree, label="Exemples de questions")

    # --- Cablage des evenements ---
    entree.submit(
        repondre, [entree, chatbot, etat_session],
        [chatbot, entree, etat_session, ligne_satisfaction],
    )
    bouton_envoyer.click(
        repondre, [entree, chatbot, etat_session],
        [chatbot, entree, etat_session, ligne_satisfaction],
    )
    bouton_reset.click(
        reinitialiser, None,
        [chatbot, etat_session, ligne_satisfaction, ligne_amelioration, commentaire_box],
    )
    bouton_oui.click(
        satisfait, [chatbot, etat_session],
        [chatbot, ligne_satisfaction, ligne_amelioration],
    )
    bouton_non.click(pas_satisfait, None, [ligne_amelioration])
    bouton_envoyer_amelioration.click(
        envoyer_amelioration, [commentaire_box, chatbot, etat_session],
        [chatbot, ligne_amelioration, commentaire_box, etat_session],
    )

demo.queue()

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    demo.launch(server_name="0.0.0.0", server_port=port)