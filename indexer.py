import argparse
import os
import time

import numpy as np
import ollama
import pandas as pd

MODELE = "bge-m3"
TAILLE_LOT = 32
ESSAIS_MAXIMUM = 10
ATTENTE_ENTRE_ESSAIS = 30
TAILLE_PASSAGE = 100
CHEVAUCHEMENT = 20
FICHIER_FINAL = "data/embeddings.npy"
FICHIER_PARTIEL = "data/embeddings_partiel.npy"
FICHIER_PASSAGES = "data/embeddings_passages.npy"
FICHIER_PARTIEL_PASSAGES = "data/embeddings_passages_partiel.npy"
FICHIER_LISTE_PASSAGES = "data/passages.csv"


def texte_du_film(film, resume):
    return f"{film['Title']} ({film['Release Year']}). {resume}"


def decouper(resume):
    """Passages de TAILLE_PASSAGE mots, CHEVAUCHEMENT mots communs entre voisins."""
    mots = resume.split()
    passages = []
    for debut in range(0, len(mots), TAILLE_PASSAGE - CHEVAUCHEMENT):
        passages.append(" ".join(mots[debut : debut + TAILLE_PASSAGE]))
        if debut + TAILLE_PASSAGE >= len(mots):
            break
    return passages


def passages_des_films(films):
    """Une ligne par passage : numéro de ligne du film et texte du passage."""
    return pd.DataFrame(
        [
            {"film": numero, "passage": passage}
            for numero, film in films.iterrows()
            for passage in decouper(film["Plot"])
        ]
    )


def normaliser(vecteurs):
    """Ramène chaque ligne à une longueur de 1."""
    normes = np.linalg.norm(vecteurs, axis=1, keepdims=True)
    return vecteurs / normes


def embarquer_lot(lot):
    """Embeddings normalisés d'un lot, avec réessai si Ollama ne répond pas."""
    for essai in range(1, ESSAIS_MAXIMUM + 1):
        try:
            reponse = ollama.embed(model=MODELE, input=lot, truncate=True)
            return normaliser(np.array(reponse["embeddings"], dtype=np.float32))
        except (ollama.ResponseError, ConnectionError) as erreur:
            if essai == ESSAIS_MAXIMUM:
                raise
            print(f"\nEssai {essai}/{ESSAIS_MAXIMUM} échoué : {erreur}")
            print(f"Nouvel essai dans {ATTENTE_ENTRE_ESSAIS} s")
            time.sleep(ATTENTE_ENTRE_ESSAIS)


def sauvegarder(vecteurs, chemin):
    """Écrit un fichier temporaire puis le renomme, pour ne jamais laisser un fichier incomplet."""
    temporaire = chemin + ".tmp"
    with open(temporaire, "wb") as fichier:
        np.save(fichier, vecteurs)
    os.replace(temporaire, chemin)


def calculer_embeddings(textes, fichier_partiel=None, textes_entre_sauvegardes=1000):
    """Embeddings de tous les textes ; avec fichier_partiel, sauvegarde régulière et reprise."""
    vecteurs = []
    if fichier_partiel and os.path.exists(fichier_partiel):
        vecteurs = list(np.load(fichier_partiel))
        print(f"Reprise au texte {len(vecteurs)}")
    derniere_sauvegarde = len(vecteurs)

    for debut in range(len(vecteurs), len(textes), TAILLE_LOT):
        vecteurs.extend(embarquer_lot(textes[debut : debut + TAILLE_LOT]))
        print(f"{len(vecteurs)}/{len(textes)} textes", end="\r")
        if fichier_partiel and len(vecteurs) - derniere_sauvegarde >= textes_entre_sauvegardes:
            sauvegarder(np.array(vecteurs, dtype=np.float32), fichier_partiel)
            derniere_sauvegarde = len(vecteurs)
    print()
    return np.array(vecteurs, dtype=np.float32)


if __name__ == "__main__":
    parseur = argparse.ArgumentParser()
    parseur.add_argument("--limite", type=int, help="ne traiter que les N premiers films")
    parseur.add_argument("--passages", action="store_true", help="un vecteur par passage de résumé")
    arguments = parseur.parse_args()

    films = pd.read_csv("data/films_propres.csv")
    if arguments.limite is not None:
        films = films.head(arguments.limite)

    if arguments.passages:
        passages = passages_des_films(films)
        textes = [texte_du_film(films.iloc[p.film], p.passage) for p in passages.itertuples()]
        print(f"{len(textes)} passages pour {len(films)} films")
        fichier_partiel, fichier_final, frequence = FICHIER_PARTIEL_PASSAGES, FICHIER_PASSAGES, 10000
    else:
        textes = [texte_du_film(film, film["Plot"]) for _, film in films.iterrows()]
        fichier_partiel, fichier_final, frequence = FICHIER_PARTIEL, FICHIER_FINAL, 1000
    if arguments.limite is not None:
        fichier_partiel = None

    depart = time.time()
    embeddings = calculer_embeddings(textes, fichier_partiel, frequence)
    print(f"Durée : {time.time() - depart:.1f} s pour {len(textes)} textes")

    if arguments.limite is None:
        if len(embeddings) != len(textes):
            raise ValueError(f"{len(embeddings)} vecteurs pour {len(textes)} textes")
        sauvegarder(embeddings, fichier_final)
        if arguments.passages:
            passages.to_csv(FICHIER_LISTE_PASSAGES, index=False)
        if os.path.exists(fichier_partiel):
            os.remove(fichier_partiel)
        print(f"Écrit {fichier_final}", embeddings.shape)
