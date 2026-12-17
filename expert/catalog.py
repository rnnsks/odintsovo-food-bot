import json
from pathlib import Path


DATA_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "restaurants.json"
)


def load_restaurants():
    with open(DATA_PATH, encoding="utf-8") as file:
        restaurants = json.load(file)

    return restaurants