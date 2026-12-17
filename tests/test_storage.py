import pytest

from storage import users
from storage import feedback

from storage.favorites import (
    add_favorite,
    remove_favorite,
    get_favorites
)

from expert.catalog import load_restaurants


@pytest.fixture(autouse=True)
def temporary_storage(tmp_path, monkeypatch):

    monkeypatch.setattr(
        users,
        "USERS_PATH",
        tmp_path / "users.json"
    )

    monkeypatch.setattr(
        feedback,
        "FEEDBACK_PATH",
        tmp_path / "feedback.json"
    )


def test_save_user():

    users.update_user(
        "test",
        cuisine="итальянская",
        budget=2000
    )

    user = users.get_user("test")

    assert user["cuisine"] == "итальянская"

    assert user["budget"] == 2000


def test_update_user():

    users.update_user(
        "test",
        budget=2000
    )

    users.update_user(
        "test",
        budget=3000
    )

    assert users.get_user("test")["budget"] == 3000


def test_delete_user():

    users.update_user(
        "test",
        budget=2000
    )

    users.delete_user("test")

    assert "test" not in users.load_users()


def test_add_favorite():

    restaurant_id = load_restaurants()[0]["id"]

    assert add_favorite(
        "test",
        restaurant_id
    ) is True

    favorites = get_favorites("test")

    assert len(favorites) == 1

    assert favorites[0]["id"] == restaurant_id


def test_duplicate_favorite():

    restaurant_id = load_restaurants()[0]["id"]

    add_favorite("test", restaurant_id)

    assert add_favorite(
        "test",
        restaurant_id
    ) is False

    assert len(get_favorites("test")) == 1


def test_remove_favorite():

    restaurant_id = load_restaurants()[0]["id"]

    add_favorite("test", restaurant_id)

    assert remove_favorite(
        "test",
        restaurant_id
    ) is True

    assert get_favorites("test") == []


def test_unknown_favorite():

    assert add_favorite(
        "test",
        -999
    ) is False


def test_save_feedback():

    feedback.save_feedback(
        user_id="test",
        recommendation_id="1",
        restaurant_ids=[1, 2, 3],
        rating="positive"
    )

    records = feedback.load_feedback()

    assert len(records) == 1

    assert records[0]["rating"] == "positive"


def test_update_feedback():

    feedback.save_feedback(
        "test",
        "1",
        [1, 2, 3],
        "positive"
    )

    feedback.save_feedback(
        "test",
        "1",
        [1, 2, 3],
        "negative"
    )

    records = feedback.load_feedback()

    assert len(records) == 1

    assert records[0]["rating"] == "negative"


def test_feedback_statistics():

    feedback.save_feedback(
        "test",
        "1",
        [1],
        "positive"
    )

    feedback.save_feedback(
        "test",
        "2",
        [2],
        "negative"
    )

    stats = feedback.get_feedback_stats()

    assert stats["total"] == 2

    assert stats["positive"] == 1

    assert stats["negative"] == 1

    assert stats["satisfaction"] == 50.0


def test_delete_feedback():

    feedback.save_feedback(
        "test",
        "1",
        [1],
        "positive"
    )

    feedback.delete_user_feedback("test")

    assert feedback.load_feedback() == []


def test_invalid_feedback():

    with pytest.raises(ValueError):

        feedback.save_feedback(
            "test",
            "1",
            [1],
            "unknown"
        )


def test_user_isolation():

    users.update_user(
        "user1",
        budget=1000
    )

    users.update_user(
        "user2",
        budget=3000
    )

    assert users.get_user("user1")["budget"] == 1000

    assert users.get_user("user2")["budget"] == 3000