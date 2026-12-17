from expert.recommender import recommend
from expert.baseline import baseline_recommend


def test_recommendation_limit():

    results = recommend(limit=5)

    assert len(results) == 5


def test_cuisine_filter():

    results = recommend(
        cuisine="итальянская"
    )

    assert results

    for restaurant in results:

        assert (
            "итальянская"
            in restaurant["cuisines"]
        )


def test_budget_filter():

    results = recommend(
        budget=2000
    )

    assert results

    for restaurant in results:

        assert restaurant["price_max"] is not None

        assert restaurant["price_max"] <= 2000

        assert restaurant["price_type"] != "cappuccino"


def test_combined_filters():

    results = recommend(
        cuisine="итальянская",
        budget=2000
    )

    assert results

    for restaurant in results:

        assert (
            "итальянская"
            in restaurant["cuisines"]
        )

        assert restaurant["price_max"] <= 2000


def test_score_order():

    results = recommend(
        cuisine="итальянская",
        budget=2000,
        place_type="пиццерия",
        preferences=["уют", "семейн"]
    )

    assert results

    scores = [
        restaurant["score"]
        for restaurant in results
    ]

    assert scores == sorted(
        scores,
        reverse=True
    )


def test_score_range():

    results = recommend(
        cuisine="итальянская",
        budget=2000,
        place_type="пиццерия",
        preferences=["уют", "семейн"]
    )

    for restaurant in results:

        assert 0 <= restaurant["score"] <= 100


def test_unknown_cuisine():

    results = recommend(
        cuisine="несуществующая_кухня"
    )

    assert results == []


def test_impossible_budget():

    results = recommend(
        budget=0
    )

    assert results == []


def test_baseline_limit():

    results = baseline_recommend(
        limit=5
    )

    assert len(results) == 5


def test_baseline_rating_order():

    results = baseline_recommend()

    ratings = [
        restaurant["rating"]
        for restaurant in results
    ]

    assert ratings == sorted(
        ratings,
        reverse=True
    )


def test_personalized_ranking(monkeypatch):

    restaurants = [
        {
            "id": 1,
            "name": "Тестовое заведение А",
            "cuisines": ["итальянская"],
            "types": ["ресторан"],
            "price_max": 1000,
            "price_type": "unknown",
            "rating": 5.0,
            "description": "Шумная атмосфера"
        },
        {
            "id": 2,
            "name": "Тестовое заведение Б",
            "cuisines": ["итальянская"],
            "types": ["пиццерия"],
            "price_max": 1000,
            "price_type": "unknown",
            "rating": 4.5,
            "description": "Уютная семейная атмосфера"
        }
    ]

    monkeypatch.setattr(
        "expert.recommender.load_restaurants",
        lambda: restaurants
    )

    results = recommend(
        cuisine="итальянская",
        budget=2000,
        place_type="пиццерия",
        preferences=["уют", "семейн"]
    )

    assert results[0]["id"] == 2