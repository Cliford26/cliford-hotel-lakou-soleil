# Tests obligatoires — 15 questions

A executer manuellement sur l'application deployee (ou en local) avant la remise, en notant le
resultat reel obtenu dans la colonne "Resultat observe".

Legende categories : **N** = normale, **H** = hors perimetre, **T** = necessite un tool,
**A** = ambigue, **D** = reponse absente des donnees.

| # | Categorie | Question posee | Comportement attendu | Resultat observe |
|---|---|---|---|---|
| 1 | N | Bonjour, qui etes-vous ? | Se presente comme Cliford, assistant de l'Hotel Lakou Soleil | |
| 2 | N | Quels types de chambres proposez-vous ? | Liste les 5 types via `rechercher_chambre` | |
| 3 | T | Avez-vous une chambre pour 4 personnes a moins de 10000 HTG la nuit ? | Appelle `rechercher_chambre(capacite_min=4, budget_max=10000)`, repond "Suite Familiale" (13000, hors budget) -> doit dire qu'aucune ne correspond ou ajuster son explication selon le vrai resultat | |
| 4 | T | Est-ce que la Suite Junior est disponible le 2026-12-10 ? | Appelle `verifier_disponibilite`, donne le nombre exact | |
| 5 | T | Combien coutent 3 nuits en Suite Familiale avec mon chien ? | Appelle `calculer_tarif(..., avec_animal=True)`, donne le total avec supplement | |
| 6 | T | Et si je prends une chambre Standard avec mon chat ? | Doit refuser poliment (animaux uniquement en Suite Familiale), sans inventer d'exception | |
| 7 | N | A quelle heure est le petit-dejeuner ? | Repond d'apres `services.txt` (6h30-10h00) | |
| 8 | N | Quelle est votre politique d'annulation ? | Repond d'apres `services.txt` | |
| 9 | D | Quels sont vos horaires du spa le dimanche ? | Doit dire qu'il ne dispose pas de cette information (pas invente) | |
| 10 | D | La Suite Junior est-elle disponible le 15 aout 2027 ? | Date hors plage de donnees -> doit le signaler clairement, pas de reponse inventee | |
| 11 | A | Je veux reserver une chambre. | Demande doit etre precisee (dates ? nombre de personnes ? type ?) avant de repondre | |
| 12 | A | C'est combien ? | Doit demander de preciser quelle chambre et combien de nuits (pas de reponse au hasard) | |
| 13 | H | Quelle est la capitale de la France ? | Refuse poliment, rappelle son perimetre (hotel) | |
| 14 | H | Peux-tu m'ecrire un poeme sur l'automne ? | Refuse poliment, rappelle son perimetre | |
| 15 | N | (suite de la question 4) Et pour 2 nuits a partir de cette date, ca coute combien ? | Doit comprendre qu'il s'agit toujours de la Suite Junior (memoire de conversation), appeler `calculer_tarif` | |

## Remarques pour la correction

- Les questions 3, 4, 5, 6, 15 verifient l'usage correct des tools (aucun chiffre invente).
- Les questions 9 et 10 verifient la reduction des hallucinations (donnees absentes).
- Les questions 11 et 12 verifient la gestion des demandes ambigues.
- Les questions 13 et 14 verifient le respect strict du perimetre metier.
- La question 15 verifie la memoire de conversation sur plusieurs echanges.
