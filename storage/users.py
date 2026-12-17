import json
from pathlib import Path
from threading import RLock


USERS_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "users.json"
)

file_lock = RLock()


def load_users():
    with file_lock:
        if not USERS_PATH.exists():
            return {}

        with open(USERS_PATH, encoding="utf-8") as file:
            return json.load(file)


def save_users(users):
    with file_lock:
        temp_path = USERS_PATH.with_suffix(".tmp")

        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(
                users,
                file,
                ensure_ascii=False,
                indent=4
            )

        temp_path.replace(USERS_PATH)


def get_user(user_id):
    users = load_users()

    return users.get(str(user_id), {
        "cuisine": None,
        "budget": None,
        "place_type": None,
        "preferences": [],
        "favorites": []
    })


def update_user(user_id, **kwargs):
    with file_lock:
        users = load_users()

        user = get_user(user_id)

        user.update(kwargs)

        users[str(user_id)] = user

        save_users(users)

        return user


def delete_user(user_id):
    with file_lock:
        users = load_users()

        users.pop(str(user_id), None)

        save_users(users)