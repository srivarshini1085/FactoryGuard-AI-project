"""Business-impact ranking for risk predictions."""

from heapq import heappop, heappush
from typing import Any, Iterable, Mapping


def top_risks(
    predictions: Iterable[Mapping[str, Any]],
) -> list[Mapping[str, Any]]:
    """Return all predictions, highest business impact first.

    Python's ``heapq`` is a min-heap, so negated weighted scores implement a
    max-heap. The index keeps ties deterministic and serves as a unique key
    into the accompanying hash map.
    """
    max_heap: list[tuple[float, int]] = []
    predictions_by_index: dict[int, Mapping[str, Any]] = {}

    for index, prediction in enumerate(predictions):
        impact = prediction.get("business_impact", {})
        units_at_risk = impact.get("units_at_risk", 0) if isinstance(impact, Mapping) else 0
        weighted_score = float(prediction.get("risk_score", 0)) * float(units_at_risk)
        predictions_by_index[index] = prediction
        heappush(max_heap, (-weighted_score, index))

    ranked: list[Mapping[str, Any]] = []
    while max_heap:
        _, index = heappop(max_heap)
        ranked.append(predictions_by_index[index])
    return ranked

