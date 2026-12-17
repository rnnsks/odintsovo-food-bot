import json

from pathlib import Path
from datetime import datetime, timezone
from threading import RLock


FEEDBACK_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "feedback.json"
)

file_lock = RLock()


def load_feedback():

    with file_lock:

        if not FEEDBACK_PATH.exists():
            return []

        with open(
            FEEDBACK_PATH,
            encoding="utf-8"
        ) as file:

            return json.load(file)


def write_feedback(feedback):

    with file_lock:

        temp_path = FEEDBACK_PATH.with_suffix(".tmp")

        with open(
            temp_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                feedback,
                file,
                ensure_ascii=False,
                indent=4
            )

        temp_path.replace(FEEDBACK_PATH)


def save_feedback(
    user_id,
    recommendation_id,
    restaurant_ids,
    rating
):

    if rating not in ("positive", "negative"):
        raise ValueError("Некорректная оценка")

    with file_lock:

        feedback = load_feedback()

        record = {
            "user_id": str(user_id),
            "recommendation_id": str(recommendation_id),
            "restaurant_ids": restaurant_ids,
            "rating": rating,
            "created_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

        feedback = [
            item for item in feedback
            if not (
                item["user_id"] == str(user_id)
                and item["recommendation_id"]
                == str(recommendation_id)
            )
        ]

        feedback.append(record)

        write_feedback(feedback)

        return record


def delete_user_feedback(user_id):

    with file_lock:

        feedback = load_feedback()

        feedback = [
            item for item in feedback
            if item["user_id"] != str(user_id)
        ]

        write_feedback(feedback)


def get_feedback_stats():

    feedback = load_feedback()

    positive = sum(
        1 for item in feedback
        if item["rating"] == "positive"
    )

    negative = sum(
        1 for item in feedback
        if item["rating"] == "negative"
    )

    total = positive + negative

    satisfaction = (
        round(positive / total * 100, 2)
        if total else 0
    )

    return {
        "total": total,
        "positive": positive,
        "negative": negative,
        "satisfaction": satisfaction
    }