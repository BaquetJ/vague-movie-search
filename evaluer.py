import argparse
import os
import re
import sys

import numpy as np
import pandas as pd

from indexer import embarquer_lot

FICHIER_QUESTIONS = "questions_test.csv"
PREFIXE_A_RETIRER = re.compile(r"^c['’]est quoi le film où\s*", re.IGNORECASE)


def nettoyer_question(question):
    return PREFIXE_A_RETIRER.sub("", question)


def meilleur_score_par_film(scores_passages, film_du_passage, nombre_de_films):
    """Score d'un film = score de son meilleur passage."""
    scores = np.full(nombre_de_films, -np.inf, dtype=np.float32)
    np.maximum.at(scores, film_du_passage, scores_passages)
    return scores


def titre_normalise(titre):
    return titre.strip().lower()


def positions_du_film(films, titre, annee):
    """Positions des films ayant ce titre (sans casse ni espaces autour) et cette année."""
    memes_titres = films["Title"].map(titre_normalise) == titre_normalise(titre)
    return np.flatnonzero(memes_titres & (films["Release Year"] == annee))


def rang(scores, position):
    """Rang à partir de 1 : un de plus que le nombre de films mieux notés."""
    return 1 + int((scores > scores[position]).sum())


if __name__ == "__main__":
    parseur = argparse.ArgumentParser()
    parseur.add_argument("--nettoyer", action="store_true", help="retirer « c'est quoi le film où »")
    parseur.add_argument("--passages", action="store_true", help="utiliser les vecteurs des passages")
    arguments = parseur.parse_args()

    questions = pd.read_csv(FICHIER_QUESTIONS, sep=";")
    films = pd.read_csv("data/films_propres.csv")

    introuvables = [
        f"{q.titre} ({q.annee})"
        for q in questions.itertuples()
        if len(positions_du_film(films, q.titre, q.annee)) == 0
    ]
    if introuvables:
        print("Films introuvables dans data/films_propres.csv :", *introuvables, sep="\n - ")
        sys.exit(1)

    if arguments.passages:
        embeddings = np.load("data/embeddings_passages.npy")
        film_du_passage = pd.read_csv("data/passages.csv")["film"].to_numpy()
    else:
        embeddings = np.load("data/embeddings.npy")

    lignes = []
    for q in questions.itertuples():
        question = nettoyer_question(q.question) if arguments.nettoyer else q.question
        scores = embeddings @ embarquer_lot([question])[0]
        if arguments.passages:
            scores = meilleur_score_par_film(scores, film_du_passage, len(films))
        premier = films.iloc[int(np.argmax(scores))]
        lignes.append(
            {
                "question": question,
                "film_attendu": f"{q.titre} ({q.annee})",
                "rang": min(rang(scores, p) for p in positions_du_film(films, q.titre, q.annee)),
                "premier": f"{premier['Title']} ({premier['Release Year']})",
            }
        )

    resultats = pd.DataFrame(lignes)
    print(resultats.to_string(index=False, max_colwidth=60))
    for seuil in (1, 5, 10):
        libelle = "En 1re place" if seuil == 1 else f"Dans les {seuil} premiers"
        print(f"{libelle} : {(resultats['rang'] <= seuil).sum()}/{len(resultats)}")
    print(f"Rang médian : {resultats['rang'].median():g}")

    suffixe = ("_nettoyer" if arguments.nettoyer else "") + ("_passages" if arguments.passages else "")
    fichier_resultats = f"resultats/evaluation_bge-m3{suffixe}.csv"
    os.makedirs("resultats", exist_ok=True)
    resultats.to_csv(fichier_resultats, index=False)
    print("Écrit", fichier_resultats)
