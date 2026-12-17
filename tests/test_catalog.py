from expert.catalog import load_restaurants


def test_catalog_not_empty():
    restaurants = load_restaurants()

    assert len(restaurants) > 0


def test_catalog_size():
    restaurants = load_restaurants()

    assert len(restaurants) == 101


def test_unique_ids():
    restaurants = load_restaurants()

    ids = [
        restaurant["id"]
        for restaurant in restaurants
    ]

    assert len(ids) == len(set(ids))


def test_required_fields():
    restaurants = load_restaurants()

    required_fields = {
        "id",
        "name",
        "address",
        "types",
        "cuisines",
        "price_min",
        "price_max",
        "price_type",
        "rating",
        "description"
    }

    for restaurant in restaurants:

        assert required_fields.issubset(
            restaurant.keys()
        )


def test_restaurant_names():
    restaurants = load_restaurants()

    for restaurant in restaurants:

        assert isinstance(
            restaurant["name"], str
        )

        assert restaurant["name"].strip()


def test_rating_range():
    restaurants = load_restaurants()

    for restaurant in restaurants:

        assert 0 <= restaurant["rating"] <= 5


def test_price_range():
    restaurants = load_restaurants()

    for restaurant in restaurants:

        minimum = restaurant["price_min"]
        maximum = restaurant["price_max"]

        if minimum is not None:

            assert minimum >= 0

        if maximum is not None:

            assert maximum >= 0

        if minimum is not None and maximum is not None:

            assert minimum <= maximum


def test_categories():
    restaurants = load_restaurants()

    for restaurant in restaurants:

        assert isinstance(
            restaurant["cuisines"], list
        )

        assert isinstance(
            restaurant["types"], list
        )