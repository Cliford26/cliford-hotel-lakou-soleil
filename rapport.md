# Rapport court — Assistant IA metier "Cliford" (Hotel Lakou Soleil)

Projet individuel — Cliford COFFY — cours Intelligence artificielle

## 1. Architecture

L'application est decoupee en modules independants :

- **`app.py`** : interface Gradio (conversation, boutons de satisfaction, reinitialisation,
  exemples de questions).
- **`conversation.py`** : orchestrateur. Construit le message systeme (identite + fiche services),
  appelle le LLM (OpenAI ou Hugging Face via une interface commune), gere la boucle d'appel des
  tools (function calling) et toutes les erreurs (cle API absente, API indisponible, question
  vide).
- **`tools.py`** : trois fonctions metier (`rechercher_chambre`, `verifier_disponibilite`,
  `calculer_tarif`) qui lisent `data/chambres.xlsx` et `data/disponibilite.csv` avec `pandas`, et
  renvoient toujours un dictionnaire structure (jamais une exception brute).
- **`journalisation.py`** : ecrit deux journaux CSV distincts — un journal technique
  (horodatage, question, tool utilise, temps de reponse, satisfaction) et un journal de
  satisfaction client (date, question, reponse, satisfaction, commentaire).
- **`config.py` / `prompts.py`** : identite de l'assistant, perimetre metier, choix du
  fournisseur de LLM via variables d'environnement.

Voir `architecture.png` pour le schema complet du flux :
`Utilisateur → Gradio → Orchestrateur Python → LLM ↔ Tools/Fichiers → Reponse → Satisfaction/Logs`.

## 2. Choix du modele

Le projet utilise le client Python `openai`, pointe soit vers l'API OpenAI, soit vers l'endpoint
compatible OpenAI de Hugging Face (`router.huggingface.co/v1`) — un seul code d'appel pour les deux
fournisseurs, ce qui facilite la comparaison (section 16 du cahier des charges, voir
`comparaison_modeles.md`). Le modele par defaut est `gpt-4o-mini` : il supporte nativement le
function calling necessaire aux trois tools, avec un cout et un temps de reponse adaptes a un
assistant conversationnel grand public. Le choix final et sa justification chiffree sont a
completer dans `comparaison_modeles.md` apres execution reelle des tests sur les deux
configurations.

## 3. Principaux tests effectues

Quinze questions de test ont ete preparees dans `tests.md`, couvrant cinq categories : questions
normales, questions hors perimetre, questions necessitant un tool, questions ambigues, et questions
dont la reponse est absente des donnees metier (horaires du dimanche non precises, date hors de la
plage de disponibilite couverte). Chaque fonction de `tools.py` a egalement ete testee de maniere
unitaire (hors interface, directement en Python) pour verifier les cas limites : type de chambre
inconnu, date hors plage, refus du supplement animal pour une chambre non habilitee.

## 4. Difficultes rencontrees

- **Environnement de developpement sans acces reseau pour l'installation de paquets** : `gradio`
  et `openai` n'ont pas pu etre installes ni executes directement pendant le developpement. Le
  code a donc ete valide par verification de syntaxe (`py_compile`) et par des tests unitaires
  directs des modules ne dependant pas de ces paquets (`tools.py`, `journalisation.py`,
  `conversation.py` avec simulation de l'absence de cle API). **Un test complet de bout en bout
  avec une vraie cle API, en local ou sur le Space, reste a faire avant la remise finale.**
- **Compromis entre fiabilite et liberte du LLM pour la satisfaction client** : plutot que de
  demander au LLM de detecter lui-meme la satisfaction dans le texte libre (fragile), le choix a
  ete fait d'utiliser des boutons dedies (👍/👎) geres par le code, ce qui garantit une
  journalisation fiable.
- **Anti-hallucination sur les donnees temporelles** : la plage de disponibilite est volontairement
  limitee a 30 jours pour pouvoir tester explicitement le cas "date hors donnees" sans avoir a
  generer une plage infinie.

## 5. Limites

- Pas de reservation ferme ni de paiement : l'assistant informe, il ne transactionne pas.
- La robustesse du function calling depend du modele choisi, en particulier cote Hugging Face ou
  tous les modeles ne supportent pas le format "tools" de maniere identique.
- Les journaux CSV sont stockes dans le conteneur du Space : non persistants entre deux
  redeploiements (pas de base de donnees externe dans cette version).
- Un Space Hugging Face gratuit peut se mettre en veille apres inactivite (delai de reveil au
  premier appel).

## 6. Ameliorations futures

- Ajouter un systeme RAG sur des documents plus longs (CGV completes, guide touristique local).
- Support multilingue (francais/creole/anglais) detecte automatiquement.
- Authentification legere pour retrouver l'historique d'un client entre deux sessions.
- Export PDF du recapitulatif de sejour, envoi par email.
- Tableau de bord (statistiques satisfaction, questions les plus frequentes) a partir des CSV de
  journalisation.
