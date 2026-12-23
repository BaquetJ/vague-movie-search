import numpy as np
import pandas as pd

from evaluer import meilleur_score_par_film, nettoyer_question, positions_du_film, rang

FILMS = pd.DataFrame(
    {
        "Title": ["Jaws", "  jaws ", "Jaws", "Shrek"],
        "Release Year": [1975, 1975, 1987, 2001],
    }
)


def test_rang():
    scores = np.array([0.2, 0.9, 0.5, 0.7])
    assert rang(scores, 1) == 1
    assert rang(scores, 3) == 2
    assert rang(scores, 0) == 4


def test_comparaison_des_titres():
    assert list(positions_du_film(FILMS, "JAWS ", 1975)) == [0, 1]
    assert list(positions_du_film(FILMS, "Jaws", 1987)) == [2]
    assert list(positions_du_film(FILMS, "Jaws", 2001)) == []


def test_nettoyer_question():
    assert nettoyer_question("c'est quoi le film où un requin attaque") == "un requin attaque"
    assert nettoyer_question("C'EST QUOI LE FILM OÙ un requin attaque") == "un requin attaque"
    assert nettoyer_question("c’est quoi le film où un requin attaque") == "un requin attaque"
    assert nettoyer_question("un requin attaque un bateau") == "un requin attaque un bateau"


def test_meilleur_passage_par_film():
    scores_passages = np.array([0.1, 0.9, 0.5, 0.3, 0.7], dtype=np.float32)
    film_du_passage = np.array([0, 0, 1, 2, 2])
    scores = meilleur_score_par_film(scores_passages, film_du_passage, nombre_de_films=4)
    np.testing.assert_allclose(scores[:3], [0.9, 0.5, 0.7])
    assert scores[3] == -np.inf
