# Cliford — Assistant IA metier de l'Hotel Lakou Soleil

Projet individuel — cours *Intelligence artificielle* — **Cliford COFFY**

Assistant conversationnel (chatbot) specialise pour un hotel fictif, developpe en Python avec
Gradio, un LLM (OpenAI ou Hugging Face) et des outils (function calling) s'appuyant sur des
donnees metier reelles (Excel, CSV, TXT).

## 1. Business choisi et besoin metier

**Hotel Lakou Soleil** (hotel fictif). Besoin : permettre aux clients (ou prospects) d'obtenir
instantanement, 24h/24, des informations fiables sur :
- les types de chambres disponibles et leurs caracteristiques ;
- les tarifs (avec calcul automatique selon le nombre de nuits, et le supplement animal le cas
  echeant) ;
- la disponibilite reelle d'un type de chambre a une date donnee ;
- les horaires, services et politiques de l'hotel (annulation, animaux, paiement...).

Sans assistant, ces questions mobiliseraient la reception en continu ; l'assistant repond aux
demandes simples et guide le client vers la reception pour tout ce qui sort de son perimetre
(reservation ferme, paiement, litige...).

## 2. Fonctionnement de l'assistant

1. A l'ouverture, l'assistant se presente (identite codee en dur, pas generee par le LLM, pour
   garantir qu'elle est toujours correcte).
2. Chaque message de l'utilisateur est envoye, avec l'historique de la conversation et la fiche
   services, a un LLM (OpenAI ou Hugging Face, configurable).
3. Le LLM peut appeler jusqu'a 3 **tools** Python (`rechercher_chambre`, `verifier_disponibilite`,
   `calculer_tarif`) qui lisent les fichiers metier reels — il ne repond jamais sur les prix ou
   disponibilites sans passer par ces outils (anti-hallucination).
4. Apres chaque reponse, l'utilisateur est invite a dire si la reponse lui convient (boutons
   👍 / 👎). Un retour negatif declenche une demande de precision puis une reponse amelioree.
5. Chaque echange est journalise (horodatage, question, outil utilise, temps de reponse,
   satisfaction) dans `logs/journalisation.csv`, et chaque retour de satisfaction est trace dans
   `logs/satisfaction.csv`.

## 3. Donnees metier utilisees (`data/`)

| Fichier | Contenu |
|---|---|
| `chambres.xlsx` | 5 types de chambres : description, capacite, prix/nuit (HTG), etage, equipements |
| `disponibilite.csv` | Nombre de chambres disponibles par type et par date, sur 30 jours (a partir du 2026-12-07) |
| `services.txt` | Horaires, services, politique d'annulation, moyens de paiement, contact |

## 4. Tools (function calling)

| Tool | Role |
|---|---|
| `rechercher_chambre(type_chambre, capacite_min, budget_max)` | Recherche les chambres correspondant a des criteres |
| `verifier_disponibilite(type_chambre, date)` | Verifie le nombre de chambres disponibles a une date precise |
| `calculer_tarif(type_chambre, nombre_nuits, avec_animal)` | Calcule le prix total d'un sejour |

Les trois fonctions sont definies dans `tools.py`, avec gestion d'erreur explicite (type de
chambre inconnu, date hors plage de donnees, fichier manquant...) : elles ne renvoient jamais
d'exception brute, mais un dictionnaire `{"erreur": "..."}` exploitable par le LLM pour repondre
honnetement.

## 5. Modele utilise

Le fournisseur et le modele sont configurables sans toucher au code, via variables d'environnement
(voir `.env.example` et `config.py`) :

- `MODEL_PROVIDER=openai` + `OPENAI_API_KEY` + `OPENAI_MODEL` (par defaut `gpt-4o-mini`)
- `MODEL_PROVIDER=hf` + `HF_TOKEN` + `HF_MODEL` (par defaut `meta-llama/Llama-3.1-8B-Instruct`,
  via l'endpoint compatible OpenAI de Hugging Face : `router.huggingface.co/v1`)

Voir `comparaison_modeles.md` pour la justification du modele retenu.

## 6. Instructions pour executer en local

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env              # puis renseignez votre cle API dans .env
# sous Linux/Mac :
export $(grep -v '^#' .env | xargs)
# sous Windows (PowerShell) :
#   Get-Content .env | ForEach-Object { if ($_ -match '^(.*)=(.*)$') { [System.Environment]::SetEnvironmentVariable($matches[1], $matches[2]) } }

python app.py
```

L'interface s'ouvre sur `http://127.0.0.1:7860`.

## 7. Deploiement sur Hugging Face Spaces

1. Creer un nouveau Space : https://huggingface.co/new-space — SDK **Gradio**, visibilite publique.
2. Pousser tout le contenu de ce dossier (y compris `app.py`, `requirements.txt`, `data/`) dans le
   depot du Space (`git push`, ou upload via l'interface web).
3. Dans **Settings > Variables and secrets** du Space, ajouter en tant que **Secrets** (jamais en
   variables publiques) :
   - `OPENAI_API_KEY` (et/ou `HF_TOKEN` selon le fournisseur choisi)
   - `MODEL_PROVIDER` (`openai` ou `hf`)
   - eventuellement `OPENAI_MODEL` / `HF_MODEL`
4. Le Space installe automatiquement `requirements.txt` et lance `app.py`. L'URL publique du Space
   est l'URL a transmettre pour l'evaluation.

## 8. Disponibilite 24/7 et limites des Spaces gratuits

Un Space gratuit (CPU basic) peut se mettre en veille apres une periode d'inactivite ; le premier
appel apres une veille peut donc prendre quelques secondes de plus (redemarrage du conteneur).
En dehors de ce delai de reveil, l'application reste fonctionnelle en continu tant que le Space
est publie. Documentez ici le comportement reellement observe sur votre Space avant la correction.

## 9. Gestion des erreurs (voir `conversation.py`)

| Cas | Comportement |
|---|---|
| Fichier metier introuvable | Message clair renvoye par le tool, jamais de crash |
| Cle API absente | "La cle API n'est pas configuree pour le moment..." |
| API indisponible / erreur reseau | "Une erreur technique empeche momentanement l'acces au service..." |
| Question vide | "Je n'ai pas recu de question..." |
| Resultat non trouve dans les donnees | Le tool renvoie un message explicite, jamais une valeur inventee |

Aucune trace Python (`traceback`) n'est jamais affichee au client ; elle est seulement imprimee
cote serveur (console) pour le debogage.

## 10. Limites connues

- Les donnees de disponibilite ne couvrent que 30 jours a partir du 2026-12-07 ; au-dela, l'outil
  renvoie une erreur explicite plutot qu'une reponse inventee.
- La reservation n'est pas finalisable depuis l'assistant (pas de paiement ni d'ecriture dans les
  donnees) : il oriente vers la reception pour la confirmation.
- Le support de function calling varie selon le modele Hugging Face choisi ; privilegier un modele
  documente comme compatible "tools" sur le routeur HF.
- Fichier `logs/*.csv` : stockage local au conteneur du Space, non persistant entre deux
  redeploiements (a documenter si l'evaluation en depend).

## 11. Structure du depot

```
.
├── app.py                 # Interface Gradio
├── conversation.py         # Orchestrateur LLM + tools + gestion d'erreurs
├── config.py               # Identite, fournisseur de modele, chemins
├── prompts.py               # Prompt systeme (perimetre, anti-hallucination...)
├── tools.py                 # Les 3 tools + schema function calling
├── journalisation.py        # Logs CSV (journal technique + satisfaction)
├── data/
│   ├── chambres.xlsx
│   ├── disponibilite.csv
│   └── services.txt
├── logs/                    # Genere automatiquement a l'execution
├── tests.md                  # 15 questions de test obligatoires
├── comparaison_modeles.md    # Tableau de comparaison de 2 modeles
├── architecture.png          # Schema d'architecture
├── rapport.md                 # Rapport court (max 3 pages)
├── requirements.txt
└── .env.example
```
