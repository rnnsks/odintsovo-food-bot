import json
import time

from pathlib import Path
from statistics import mean

from expert.catalog import load_restaurants
from expert.baseline import baseline_recommend
from expert.recommender import recommend

from evaluation.metrics import (
    precision_at_k,
    recall_at_k,
    ndcg_at_k
)


ROOT = Path(__file__).resolve().parent.parent

TEST_PATH = ROOT / "data" / "test_queries.json"

RESULT_PATH = ROOT / "data" / "evaluation_results.json"

K = 5


def load_test_queries():

    with open(
        TEST_PATH,
        encoding="utf-8"
    ) as file:

        return json.load(file)


def evaluate_query(query, algorithm):

    params = query["params"]

    relevant_ids = query["relevant_ids"]

    started = time.perf_counter()

    if algorithm == "baseline":

        restaurants = baseline_recommend(
            cuisine=params.get("cuisine"),
            budget=params.get("budget"),
            limit=K
        )

    else:

        restaurants = recommend(
            cuisine=params.get("cuisine"),
            budget=params.get("budget"),
            place_type=params.get("place_type"),
            preferences=params.get("preferences", []),
            limit=K
        )

    elapsed = (
        time.perf_counter() - started
    ) * 1000

    recommended_ids = [
        restaurant["id"]
        for restaurant in restaurants
    ]

    return {
        "query_id": query["id"],
        "recommended_ids": recommended_ids,
        "relevant_ids": relevant_ids,

        "precision": precision_at_k(
            recommended_ids,
            relevant_ids,
            K
        ),

        "recall": recall_at_k(
            recommended_ids,
            relevant_ids,
            K
        ),

        "ndcg": ndcg_at_k(
            recommended_ids,
            relevant_ids,
            K
        ),

        "latency_ms": elapsed
    }


def summarize(results):

    return {
        "precision_at_5": round(
            mean(r["precision"] for r in results),
            4
        ),

        "recall_at_5": round(
            mean(r["recall"] for r in results),
            4
        ),

        "ndcg_at_5": round(
            mean(r["ndcg"] for r in results),
            4
        ),

        "mean_latency_ms": round(
            mean(r["latency_ms"] for r in results),
            3
        )
    }


def main():

    queries = load_test_queries()

    if not queries:

        print("Тестовый датасет пока пуст.")

        return

    catalog_ids = {
        restaurant["id"]
        for restaurant in load_restaurants()
    }

    for query in queries:

        relevant_ids = query["relevant_ids"]

        if not relevant_ids:

            raise ValueError(
                f"Нет разметки запроса {query['id']}"
            )

        if not set(relevant_ids).issubset(catalog_ids):

            raise ValueError(
                f"Неизвестные ID в запросе {query['id']}"
            )

    results = {}

    for algorithm in (
        "baseline",
        "intelligent"
    ):

        details = [
            evaluate_query(query, algorithm)
            for query in queries
        ]

        results[algorithm] = {
            "summary": summarize(details),
            "details": details
        }

    output = {
        "test_queries_count": len(queries),
        "k": K,
        "results": results
    }

    with open(
        RESULT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\nРЕЗУЛЬТАТЫ ОЦЕНКИ")
    print("=" * 50)

    print(
        f"Количество запросов: {len(queries)}"
    )

    for algorithm, result in results.items():

        print(f"\n{algorithm.upper()}")

        for metric, value in result["summary"].items():

            print(f"{metric}: {value}")

    print(
        "\nРезультаты сохранены:",
        RESULT_PATH
    )


if __name__ == "__main__":
    main()