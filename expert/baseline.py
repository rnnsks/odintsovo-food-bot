from expert.catalog import load_restaurants


def baseline_recommend(cuisine=None, budget=None, limit=5):
    restaurants = load_restaurants()
    suitable = []

    for restaurant in restaurants:

        if cuisine:
            if cuisine.lower() not in restaurant["cuisines"]:
                continue

        if budget is not None:
            price = restaurant["price_max"]

            if restaurant["price_type"] == "cappuccino":
                continue

            if price is None or price > budget:
                continue

        suitable.append(restaurant)

    suitable.sort(
        key=lambda restaurant: restaurant["rating"],
        reverse=True
    )

    return suitable[:limit]