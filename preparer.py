import pandas as pd

MOTS_MINIMUM = 20


def nettoyer(films):
    """Retire les résumés en double puis les résumés trop courts."""
    films = films.drop_duplicates(subset="Plot", keep="first")
    assez_longs = films["Plot"].str.split().str.len() >= MOTS_MINIMUM
    return films[assez_longs]


if __name__ == "__main__":
    films = pd.read_csv("data/wiki_movie_plots_deduped.csv")
    print("Films lus :", len(films))

    sans_doublons = films.drop_duplicates(subset="Plot", keep="first")
    print("Après retrait des doublons :", len(sans_doublons))

    films_propres = nettoyer(films)
    print("Après retrait des résumés courts :", len(films_propres))

    films_propres.to_csv("data/films_propres.csv", index=False)
