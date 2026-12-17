from storage.users import get_user, update_user
from llm.memory import get_history
from llm.extractor import extract_preferences


def save_profile(user_id):
    history = get_history(user_id)

    messages = []

    for item in history:
        if item.role == "user":
            for part in item.parts or []:
                if part.text:
                    messages.append(part.text)

    if not messages:
        return None

    text = "\n".join(messages)
    params = extract_preferences(text)

    if not isinstance(params, dict):
        raise ValueError("Некорректный ответ ИИ")

    updates = {}

    for key in ("cuisine", "place_type"):
        value = params.get(key)

        if isinstance(value, str) and value.strip():
            updates[key] = value.strip().lower()

    budget = params.get("budget")

    if type(budget) is int and budget > 0:
        updates["budget"] = budget

    preferences = params.get("preferences", [])

    allowed = {
        "уют", "семейн", "спокойн",
        "романтич", "музык", "террас",
        "дет", "тих", "празднич"
    }

    if isinstance(preferences, list):
        preferences = [
            p for p in preferences
            if isinstance(p, str) and p in allowed
        ]

        if preferences:
            updates["preferences"] = preferences

    if not updates:
        return None

    return update_user(user_id, **updates)


def format_profile(user_id):
    user = get_user(user_id)

    cuisine = user.get("cuisine") or "не указана"
    budget = user.get("budget")
    place_type = user.get("place_type") or "не указан"

    labels = {
        "уют": "уютная атмосфера",
        "семейн": "семейная атмосфера",
        "спокойн": "спокойная атмосфера",
        "романтич": "романтическая атмосфера",
        "музык": "музыка",
        "террас": "терраса",
        "дет": "подходит для детей",
        "тих": "тихая атмосфера",
        "празднич": "праздничная атмосфера"
    }

    preferences = ", ".join(
        labels.get(p, p)
        for p in user.get("preferences", [])
    ) or "не указаны"

    favorites = len(user.get("favorites", []))

    budget_text = (
        f"{budget} ₽" if budget else "не указан"
    )

    return (
        "❤️ Твой персональный профиль\n\n"
        f"🍝 Любимая кухня: {cuisine}\n\n"
        f"💰 Привычный бюджет: {budget_text}\n\n"
        f"🍽 Тип заведения: {place_type}\n\n"
        f"✨ Предпочтения: {preferences}\n\n"
        f"⭐ Избранных заведений: {favorites}"
    )