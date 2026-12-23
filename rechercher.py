import sys

import numpy as np
import ollama
import pandas as pd

from indexer import MODELE, normaliser


def plus_proches(vecteur_question, embeddings, k=5):
    """Positions et scores des k films les plus proches, du meilleur au moins bon."""
    scores = embeddings @ vecteur_question
    positions = np.argsort(-scores)[:k]
    return positions, scores[positions]


def rechercher(question, k=5):
    films = pd.read_csv("data/films_propres.csv")
    embeddings = np.load("data/embeddings.npy")
    if len(embeddings) != len(films):
        raise ValueError(
            f"{len(embeddings)} embeddings pour {len(films)} films : relancez indexer.py"
        )

    reponse = ollama.embed(model=MODELE, input=[question], truncate=True)
    vecteur_question = normaliser(np.array(reponse["embeddings"], dtype=np.float32))[0]
    positions, scores = plus_proches(vecteur_question, embeddings, k)
    resultats = films.iloc[positions][["Title", "Release Year"]].copy()
    resultats["Score"] = scores
    return resultats


if __name__ == "__main__":
    question = " ".join(sys.argv[1:])
    print(rechercher(question).to_string(index=False))
