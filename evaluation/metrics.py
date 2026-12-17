import math


def precision_at_k(
    recommended_ids,
    relevant_ids,
    k=5
):

    if k <= 0:
        return 0.0

    recommended = set(
        recommended_ids[:k]
    )

    relevant = set(relevant_ids)

    matches = len(
        recommended & relevant
    )

    return matches / k


def recall_at_k(
    recommended_ids,
    relevant_ids,
    k=5
):

    relevant = set(relevant_ids)

    if not relevant or k <= 0:
        return 0.0

    recommended = set(
        recommended_ids[:k]
    )

    matches = len(
        recommended & relevant
    )

    return matches / len(relevant)


def ndcg_at_k(
    recommended_ids,
    relevant_ids,
    k=5
):

    relevant = set(relevant_ids)

    if not relevant or k <= 0:
        return 0.0

    dcg = 0.0

    seen = set()

    for position, restaurant_id in enumerate(
        recommended_ids[:k],
        start=1
    ):

        if (
            restaurant_id in relevant
            and restaurant_id not in seen
        ):

            dcg += (
                1 / math.log2(position + 1)
            )

        seen.add(restaurant_id)

    ideal_count = min(
        len(relevant),
        k
    )

    idcg = sum(
        1 / math.log2(position + 1)
        for position in range(
            1,
            ideal_count + 1
        )
    )

    return dcg / idcg if idcg else 0.0