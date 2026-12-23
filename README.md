# vague-movie-search

[![CI](https://github.com/BaquetJ/vague-movie-search/actions/workflows/ci.yml/badge.svg?branch=dev)](https://github.com/BaquetJ/vague-movie-search/actions/workflows/ci.yml)

Retrouver un film à partir d'un souvenir vague : « un ogre qui se marie avec une princesse » doit mener à *Shrek*.

**État : projet en cours.** Aujourd'hui, c'est une recherche par le sens en ligne de commande. L'explication des résultats par un LLM (RAG), l'API et la page web viendront ensuite.

## Comment ça marche

1. `preparer.py` retire les doublons et les résumés de moins de 20 mots : 33 270 films gardés sur 34 886 lignes.
2. `indexer.py` transforme chaque résumé en vecteur avec le modèle `bge-m3`, qui tourne en local dans Ollama.
3. `rechercher.py` transforme la question en vecteur et affiche les 5 films les plus proches.
4. `evaluer.py` mesure à quel rang sort le film attendu.

Les questions sont en français, les résumés en anglais.

## Scores actuels

Mesurés sur 20 questions que j'ai écrites comme je les poserais à un ami, avec un vecteur par film :

| Variante | 1er | Top 5 | Top 10 | Top 20 | Rang médian |
|---|---|---|---|---|---|
| Question brute | 1/20 | 2/20 | 2/20 | 4/20 | 210 |
| Sans « c'est quoi le film où » | 1/20 | 4/20 | 4/20 | 5/20 | 44 |

La recherche ne marche donc pas encore bien. Hypothèse testée en ce moment : un seul vecteur pour un long résumé noie les détails, et un vecteur par passage de 100 mots devrait mieux les retrouver.

Ces 20 questions ont servi à choisir le nettoyage : elles ne sont plus un test neutre. 80 autres questions sont réservées pour une mesure unique, plus tard.

## Lancer le projet

Il faut Python 3.12 ou plus récent, et [Ollama](https://ollama.com).

1. Télécharger [Wikipedia Movie Plots](https://www.kaggle.com/datasets/jrobischon/wikipedia-movie-plots) et placer `wiki_movie_plots_deduped.csv` dans un dossier `data/`.
2. Lancer :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
ollama pull bge-m3
python preparer.py
python indexer.py
python rechercher.py "un ogre qui se marie avec une princesse"
python evaluer.py --nettoyer
```

L'indexation a pris 22 minutes sur une RTX 5070 Laptop.

Tests, sans données ni Ollama :

```powershell
python -m ruff check .
python -m pytest
```

## Méthode de travail

C'est mon projet : j'ai choisi le sujet, écrit les questions de test, et je décide de chaque étape, de ce qu'on mesure et de ce qu'on garde. Je travaille avec des LLM : GitHub Copilot écrit le code à partir de consignes précises, Claude m'aide à les préparer et relit le résultat. Je teste et je publie moi-même chaque lot. Les règles que je leur donne sont dans [`.github/copilot-instructions.md`](.github/copilot-instructions.md).

## Licence

Code sous licence MIT. Les données ne sont pas incluses dans ce dépôt.
