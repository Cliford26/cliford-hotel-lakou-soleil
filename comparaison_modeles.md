# Comparaison de modeles

A completer avec les resultats reellement observes en executant les 15 questions de `tests.md`
sur chaque configuration (changez simplement `MODEL_PROVIDER` / `OPENAI_MODEL` / `HF_MODEL` dans
les variables d'environnement entre deux series de tests).

## Configurations comparees

- **Modele A** : OpenAI `gpt-4o-mini` (`MODEL_PROVIDER=openai`)
- **Modele B** : Hugging Face `meta-llama/Llama-3.1-8B-Instruct` via le routeur compatible OpenAI
  de Hugging Face (`MODEL_PROVIDER=hf`)

(Vous pouvez remplacer le Modele B par un autre modele HF, ou par un second modele OpenAI comme
`gpt-4o`, selon ce qui est accessible avec vos cles API.)

## Tableau de comparaison

| Critere | Modele A (gpt-4o-mini) | Modele B (Llama-3.1-8B-Instruct, HF) |
|---|---|---|
| Qualite des reponses | *a completer* | *a completer* |
| Respect du perimetre | *a completer* | *a completer* |
| Rapidite (temps de reponse moyen, voir `logs/journalisation.csv`) | *a completer* | *a completer* |
| Utilisation correcte des outils (tools appeles au bon moment) | *a completer* | *a completer* |
| Cout estime | *a completer* (tarif OpenAI au 1000 tokens) | *a completer* (gratuit en free tier HF / cout Inference Endpoints) |
| Hallucinations observees | *a completer* | *a completer* |

## Modele finalement retenu et justification

*A completer apres les tests : expliquer en quelques phrases pourquoi le modele choisi pour la
version finale deployee offre le meilleur compromis qualite / respect du perimetre / cout / temps
de reponse pour ce cas d'usage (assistant hotelier avec function calling).*
