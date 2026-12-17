from expert.catalog import load_restaurants


def recommend(
    cuisine=None,
    budget=None,
    place_type=None,
    preferences=None,
    limit=5
):
    restaurants = load_restaurants()
    results = []

    preferences = preferences or []

    for restaurant in restaurants:
        score = 0

        # 1. Кухня — до 30 баллов
        if cuisine:
            if cuisine.lower() not in restaurant["cuisines"]:
                continue

            score += 30

        # 2. Бюджет — до 25 баллов
        if budget is not None:
            price = restaurant["price_max"]

            if restaurant["price_type"] == "cappuccino":
                continue

            if price is None or price > budget:
                continue

            score += 25

        # 3. Атмосфера — до 20 баллов
        if preferences:
            description = restaurant["description"].lower()

            matches = sum(
                1 for preference in preferences
                if preference.lower() in description
            )

            score += 20 * matches / len(preferences)

        # 4. Тип заведения — до 15 баллов
        if place_type:
            if place_type.lower() in restaurant["types"]:
                score += 15

        # 5. Рейтинг — до 10 баллов
        score += restaurant["rating"] / 5 * 10

        results.append({
            **restaurant,
            "score": round(score, 2)
        })

    results.sort(
        key=lambda restaurant: restaurant["score"],
        reverse=True
    )

    return results[:limit]