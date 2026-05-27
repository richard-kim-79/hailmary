"""Evaluation metrics for MitoAge Clock."""
import numpy as np
import pandas as pd
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error


def evaluate_clock(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    name: str = "clock",
) -> dict:
    """Compute standard aging clock metrics (mAge Table 2-compatible)."""
    return {
        "name": name,
        "R": float(np.corrcoef(y_true, y_pred)[0, 1]),
        "R²": float(r2_score(y_true, y_pred)),
        "MAE": float(mean_absolute_error(y_true, y_pred)),
        "RMSE": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "n": len(y_true),
    }


def benchmark_clocks(results: list[dict]) -> pd.DataFrame:
    """Compare multiple clock metrics in a table."""
    return pd.DataFrame(results).round(4)


def compute_c_index(
    risk_scores: np.ndarray,
    event_times: np.ndarray,
    event_observed: np.ndarray,
) -> float:
    """Concordance index (C-index) for mortality prediction.

    Simplified Harrell's C implementation.
    """
    n = len(risk_scores)
    concordant = 0
    comparable = 0

    for i in range(n):
        for j in range(i + 1, n):
            if event_observed[i] == 1 and event_observed[j] == 1:
                if event_times[i] != event_times[j]:
                    comparable += 1
                    if event_times[i] < event_times[j] and risk_scores[i] < risk_scores[j]:
                        concordant += 1
                    elif event_times[i] > event_times[j] and risk_scores[i] > risk_scores[j]:
                        concordant += 1
            elif event_observed[i] == 1 and event_observed[j] == 0:
                if event_times[i] < event_times[j]:
                    comparable += 1
                    if risk_scores[i] > risk_scores[j]:
                        concordant += 1

    if comparable == 0:
        return 0.5
    return concordant / comparable
