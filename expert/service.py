from llm.extractor import extract_preferences
from expert.recommender import recommend


def get_recommendations(user_message):

    params = extract_preferences(user_message)

    if not isinstance(params, dict):
        raise ValueError("Некорректный ответ ИИ")

    cuisine = params.get("cuisine")
    budget = params.get("budget")
    place_type = params.get("place_type")
    preferences = params.get("preferences", [])

    for value in (cuisine, place_type):
        if value is not None and not isinstance(value, str):
            raise ValueError("Некорректный текстовый параметр")

    if budget is not None:
        if type(budget) is not int or budget <= 0:
            raise ValueError("Некорректный бюджет")

    if not isinstance(preferences, list):
        raise ValueError("Некорректные предпочтения")

    if not all(isinstance(p, str) for p in preferences):
        raise ValueError("Некорректные предпочтения")

    preferences = [
        p.strip()
        for p in preferences
        if p.strip()
    ]

    if not any([cuisine, budget, place_type, preferences]):
        return {
            "text": "Уточни, какое заведение ты ищешь.",
            "restaurants": []
        }

    restaurants = recommend(
        cuisine=cuisine,
        budget=budget,
        place_type=place_type,
        preferences=preferences
    )

    if not restaurants:
        return {
            "text": (
                "Подходящих заведений не найдено. "
                "Попробуй изменить бюджет или кухню."
            ),
            "restaurants": []
        }

    lines = ["🍽 Подборка заведений для тебя:\n"]

    for i, restaurant in enumerate(restaurants, 1):

        name = restaurant["name"]
        rating = restaurant["rating"]
        address = restaurant["address"]
        price = restaurant["price_raw"]
        description = restaurant["description"]
        score = restaurant["score"]

        lines.append(
            f"{i}. {name}\n"
            f"⭐ Рейтинг: {rating}\n"
            f"💰 Стоимость: {price or 'не указана'}\n"
            f"📍 Адрес: {address or 'не указан'}\n"
            f"✨ {description[:220]}\n"
            f"📊 Баллы соответствия: {score}\n"
        )

    lines.append(
        "Цены и рейтинги указаны по нашему каталогу "
        "и могут отличаться от актуальных."
    )

    lines.append(
        "\nНажми на название заведения ниже, "
        "чтобы добавить его в избранное."
    )

    return {
        "text": "\n".join(lines),
        "restaurants": restaurants
    }
