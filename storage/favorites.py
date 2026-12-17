from storage.users import (
    get_user,
    update_user,
    file_lock
)

from expert.catalog import load_restaurants


def add_favorite(user_id, restaurant_id):

    restaurants = load_restaurants()

    exists = any(
        r["id"] == restaurant_id
        for r in restaurants
    )

    if not exists:
        return False

    with file_lock:
        user = get_user(user_id)
        favorites = user.get("favorites", [])

        if restaurant_id in favorites:
            return False

        favorites.append(restaurant_id)

        update_user(
            user_id,
            favorites=favorites
        )

        return True


def remove_favorite(user_id, restaurant_id):

    with file_lock:
        user = get_user(user_id)
        favorites = user.get("favorites", [])

        if restaurant_id not in favorites:
            return False

        favorites.remove(restaurant_id)

        update_user(
            user_id,
            favorites=favorites
        )

        return True


def get_favorites(user_id):

    user = get_user(user_id)

    favorites = user.get("favorites", [])

    restaurants = load_restaurants()

    return [
        restaurant
        for restaurant in restaurants
        if restaurant["id"] in favorites
    ]