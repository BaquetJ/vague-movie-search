# Consignes pour l'agent de code

## Code
- Écris le code le plus simple qui marche. Une fonction plutôt qu'une classe ; une classe seulement s'il y a un état à garder.
- Pas d'abstraction pour un seul cas, pas de couche « au cas où ».
- Aucune nouvelle dépendance sans mon accord.
- Suis le style du code existant : noms, docstrings et messages en français.
- Gère les erreurs qui peuvent vraiment arriver (fichier absent, réseau, saisie). Pas de `except` qui avale tout.
- Pas de code mort, de paramètre inutilisé ni d'option non demandée.
- Une fonction de plus de quarante lignes fait probablement deux choses : découpe-la.
- Annotations de type sur les signatures.
- `logging` dans le code du serveur ; `print` seulement dans les commandes.
- Les réglages (modèle, taille des passages, seuils) sont à un seul endroit, jamais recopiés.
- Aucun secret ni chemin personnel dans le code.

## Commentaires
- Docstring de module : son rôle, ce qu'il ne fait pas, les choix utiles, en 3 à 8 lignes.
- Docstring d'une à trois phrases pour toute fonction publique. Pas de sections Args / Returns / Raises.
- Un commentaire explique pourquoi, jamais ce que fait la ligne suivante.
- Pas d'émoji, pas de bannière.

## Tests
- pytest et des `assert` simples. Un test vérifie un comportement et son nom le décrit.
- Pas de test qui recopie l'implémentation.
- Jamais de réseau, d'Ollama ni d'API : remplace-les par des faux.

## Modifications
- Le plus petit diff possible. Ne reformate pas et ne renomme pas ce que la tâche ne touche pas.
- Si quelque chose manque, signale-le au lieu de le coder.
- Lance `python -m ruff check .` et `python -m pytest` avant de rendre la main.
- Aucun commit ni push.
- N'ouvre jamais `questions_llm.csv` : ce jeu de questions est réservé à la mesure finale.

## Réponses
- Courtes : ce qui a changé, pourquoi, ce qui reste.
- En cas de doute, pose une question au lieu de supposer.
