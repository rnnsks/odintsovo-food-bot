import pytest

from evaluation.metrics import (
    precision_at_k,
    recall_at_k,
    ndcg_at_k
)


def test_precision():

    result = precision_at_k(
        [1, 2, 3, 4, 5],
        [1, 2, 3]
    )

    assert result == pytest.approx(0.6)


def test_recall():

    result = recall_at_k(
        [1, 2, 3, 4, 5],
        [1, 2, 3, 6, 7]
    )

    assert result == pytest.approx(0.6)


def test_perfect_ndcg():

    result = ndcg_at_k(
        [1, 2, 3, 4, 5],
        [1, 2, 3]
    )

    assert result == pytest.approx(1.0)


def test_ndcg_order():

    first = ndcg_at_k(
        [1, 2, 3, 4, 5],
        [1, 2, 3]
    )

    second = ndcg_at_k(
        [4, 5, 1, 2, 3],
        [1, 2, 3]
    )

    assert first > second


def test_no_matches():

    assert precision_at_k(
        [1, 2],
        [3, 4]
    ) == 0

    assert recall_at_k(
        [1, 2],
        [3, 4]
    ) == 0

    assert ndcg_at_k(
        [1, 2],
        [3, 4]
    ) == 0


def test_empty_recommendations():

    assert precision_at_k(
        [],
        [1, 2]
    ) == 0

    assert recall_at_k(
        [],
        [1, 2]
    ) == 0

    assert ndcg_at_k(
        [],
        [1, 2]
    ) == 0


def test_duplicate_recommendations():

    assert precision_at_k(
        [1, 1, 1, 1, 1],
        [1]
    ) == pytest.approx(0.2)