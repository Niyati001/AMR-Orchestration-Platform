from dataclasses import dataclass
from typing import Literal

import numpy as np

CriteriaType = Literal["benefit", "cost"]

CRITERIA_TYPES: list[CriteriaType] = [
    "benefit",  # battery
    "cost",     # distance
    "cost",     # congestion
    "cost",     # workload
    "cost",     # estimated_delay
    "benefit",  # health_score
    "benefit",  # priority_compat
]

DEFAULT_WEIGHTS = np.array([0.20, 0.25, 0.15, 0.15, 0.10, 0.10, 0.05])


@dataclass
class Candidate:
    robot_id: str
    battery: float
    distance: float
    congestion: float
    workload: float
    estimated_delay: float
    health_score: float
    priority_compat: float

    def to_row(self) -> list[float]:
        return [
            self.battery,
            self.distance,
            self.congestion,
            self.workload,
            self.estimated_delay,
            self.health_score,
            self.priority_compat,
        ]


def run_topsis(
    candidates: list[Candidate],
    weights: np.ndarray | None = None,
) -> list[tuple[str, float]]:
    if not candidates:
        return []

    if weights is None:
        weights = DEFAULT_WEIGHTS

    matrix = np.array([c.to_row() for c in candidates], dtype=float)

    # Step 1: Normalize (vector normalisation)
    col_norms = np.sqrt((matrix**2).sum(axis=0))
    col_norms[col_norms == 0] = 1.0
    normalized = matrix / col_norms

    # Step 2: Apply weights
    weighted = normalized * weights

    # Step 3: Ideal best/worst per criterion type
    n_criteria = len(weights)
    ideal_best = np.empty(n_criteria)
    ideal_worst = np.empty(n_criteria)
    for j, ctype in enumerate(CRITERIA_TYPES):
        if ctype == "benefit":
            ideal_best[j] = weighted[:, j].max()
            ideal_worst[j] = weighted[:, j].min()
        else:
            ideal_best[j] = weighted[:, j].min()
            ideal_worst[j] = weighted[:, j].max()

    # Step 4: Euclidean distances
    d_best = np.sqrt(((weighted - ideal_best) ** 2).sum(axis=1))
    d_worst = np.sqrt(((weighted - ideal_worst) ** 2).sum(axis=1))

    # Step 5: Relative closeness (higher = better)
    denom = d_best + d_worst
    denom[denom == 0] = 1e-9
    scores = d_worst / denom

    ranked = sorted(
        zip([c.robot_id for c in candidates], scores.tolist()),
        key=lambda x: x[1],
        reverse=True,
    )
    return ranked
