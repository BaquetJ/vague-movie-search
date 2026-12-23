import numpy as np
import pytest

from rechercher import plus_proches

EMBEDDINGS = np.array(
    [
        [1.0, 0.0],  # film 0 : identique à la question
        [0.0, 1.0],  # film 1 : orthogonal
        [0.6, 0.8],  # film 2 : proche
        [-1.0, 0.0],  # film 3 : opposé
    ],
    dtype=np.float32,
)
QUESTION = np.array([1.0, 0.0], dtype=np.float32)


def test_bon_ordre():
    positions, scores = plus_proches(QUESTION, EMBEDDINGS, k=4)
    assert list(positions) == [0, 2, 1, 3]
    assert list(scores) == pytest.approx([1.0, 0.6, 0.0, -1.0])


def test_bon_nombre_de_resultats():
    positions, scores = plus_proches(QUESTION, EMBEDDINGS, k=2)
    assert len(positions) == 2
    assert len(scores) == 2
