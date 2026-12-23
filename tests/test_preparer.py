import pandas as pd

from preparer import nettoyer


def films_avec(*resumes):
    return pd.DataFrame({"Title": [f"Film {i}" for i in range(len(resumes))], "Plot": list(resumes)})


RESUME_20_MOTS = " ".join(["mot"] * 20)
RESUME_19_MOTS = " ".join(["mot"] * 19)


def test_doublon_retire():
    films = films_avec(RESUME_20_MOTS, RESUME_20_MOTS)
    resultat = nettoyer(films)
    assert len(resultat) == 1
    assert resultat["Title"].iloc[0] == "Film 0"


def test_resume_de_19_mots_retire():
    films = films_avec(RESUME_19_MOTS)
    assert len(nettoyer(films)) == 0


def test_resume_de_20_mots_garde():
    films = films_avec(RESUME_20_MOTS)
    assert len(nettoyer(films)) == 1
