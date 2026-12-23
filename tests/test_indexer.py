import numpy as np
import ollama
import pytest

import indexer


def faux_embed_depuis(textes_vers_vecteur, echecs_avant_succes=0):
    """Remplace ollama.embed : échoue d'abord echecs_avant_succes fois, puis renvoie un vecteur par texte."""
    appels = []

    def faux_embed(model, input, truncate):
        appels.append(list(input))
        if len(appels) <= echecs_avant_succes:
            raise ollama.ResponseError("queue pleine", 400)
        return {"embeddings": [textes_vers_vecteur(texte) for texte in input]}

    return faux_embed, appels


@pytest.fixture(autouse=True)
def sans_attente(monkeypatch):
    monkeypatch.setattr(indexer.time, "sleep", lambda secondes: None)


def test_lot_echoue_une_fois_puis_reussit(monkeypatch):
    faux_embed, appels = faux_embed_depuis(lambda texte: [3.0, 4.0], echecs_avant_succes=1)
    monkeypatch.setattr(indexer.ollama, "embed", faux_embed)

    vecteurs = indexer.embarquer_lot(["a", "b"])

    assert len(appels) == 2
    np.testing.assert_allclose(vecteurs, [[0.6, 0.8], [0.6, 0.8]])


def test_erreur_remonte_apres_dix_echecs(monkeypatch):
    faux_embed, appels = faux_embed_depuis(lambda texte: [1.0], echecs_avant_succes=10)
    monkeypatch.setattr(indexer.ollama, "embed", faux_embed)

    with pytest.raises(ollama.ResponseError):
        indexer.embarquer_lot(["a"])
    assert len(appels) == 10


def test_reprise_donne_les_memes_vecteurs(monkeypatch, tmp_path):
    textes = [str(i) for i in range(70)]
    vecteur = lambda texte: [float(texte), 1.0]
    faux_embed, _ = faux_embed_depuis(vecteur)
    monkeypatch.setattr(indexer.ollama, "embed", faux_embed)
    complet = indexer.calculer_embeddings(textes)

    fichier_partiel = str(tmp_path / "partiel.npy")
    indexer.sauvegarder(complet[:32], fichier_partiel)
    faux_embed, appels = faux_embed_depuis(vecteur)
    monkeypatch.setattr(indexer.ollama, "embed", faux_embed)
    repris = indexer.calculer_embeddings(textes, fichier_partiel)

    assert appels[0][0] == "32"
    np.testing.assert_array_equal(repris, complet)


def resume_de(nombre_de_mots):
    return " ".join(f"m{i}" for i in range(nombre_de_mots))


def test_decouper_resume_court():
    assert indexer.decouper(resume_de(100)) == [resume_de(100)]
    assert indexer.decouper(resume_de(20)) == [resume_de(20)]


def test_decouper_resume_long():
    passages = indexer.decouper(resume_de(181))
    tailles = [len(passage.split()) for passage in passages]
    assert tailles == [100, 100, 21]
    assert passages[-1].split()[-1] == "m180"


def test_decouper_mots_communs():
    premier, second = indexer.decouper(resume_de(150))
    assert premier.split()[-20:] == second.split()[:20]
    assert second.split()[20:] == resume_de(150).split()[100:]
