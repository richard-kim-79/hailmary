"""
Drug Intervention Analysis — mAge-style switch-on design.

Two complementary analyses:
1. Two-visit Δgap = (age_predicted_t2 - age_t2) - (age_predicted_t1 - age_t1)
2. Age-at-death analysis for deceased participants

Switch-on = participant started drug between visit 1 and visit 2.
Always-off = never took the drug.
"""

import numpy as np
import pandas as pd
from scipy.stats import ttest_ind


def analyze_drug_switch_on(
    X_baseline: pd.DataFrame,
    X_followup: pd.DataFrame,
    age_baseline: pd.Series,
    age_followup: pd.Series,
    drug_name: str,
    drug_mask: pd.Series,
    age_strata: list[tuple[str, int, int]] | None = None,
    clock=None,
) -> dict:
    """mAge-style two-visit drug switch-on analysis.

    Computes Δgap = (predicted_t2 - age_t2) - (predicted_t1 - age_t1)
    and tests if switch-on group has significantly different Δgap.

    Parameters
    ----------
    X_baseline, X_followup : pd.DataFrame
        Protein NPX at visit 1 and visit 2.
    age_baseline, age_followup : pd.Series
        Chronological age at each visit.
    drug_name : str
        Drug name for reporting.
    drug_mask : pd.Series (bool)
        True = switch-on (started drug between visits).
    age_strata : list of (label, min_age, max_age)
        Age strata for subgroup analysis.
    clock : MitoAgeClock
        Fitted clock. If None, uses internal.

    Returns
    -------
    results : dict
        Per-stratum Δgap statistics.
    """
    from .age_clock import MitoAgeClock

    if clock is None:
        clock = MitoAgeClock()
        clock.fit(X_baseline, age_baseline)

    # Compute Δgap for all participants
    gap_baseline = clock.predict_gap(X_baseline, age_baseline)
    gap_followup = clock.predict_gap(X_followup, age_followup)
    delta_gap = gap_followup - gap_baseline

    # Ensure numpy arrays for mask ops (avoid pandas index alignment issues)
    age_b = np.asarray(age_baseline)
    drug_b = np.asarray(drug_mask, dtype=bool)

    results = {"drug": drug_name}

    if age_strata is None:
        age_strata = [("all", 0, 120), ("<55", 0, 55), ("55-65", 55, 65), (">65", 65, 120)]

    strata_results = []
    for label, lo, hi in age_strata:
        mask = (age_b >= lo) & (age_b < hi)
        on_mask = mask & drug_b
        off_mask = mask & ~drug_b

        if on_mask.sum() < 5 or off_mask.sum() < 5:
            strata_results.append({
                "stratum": label,
                "n_switch_on": int(on_mask.sum()),
                "n_always_off": int(off_mask.sum()),
                "delta_gap_on": np.nan,
                "delta_gap_off": np.nan,
                "mean_diff": np.nan,
                "p_value": np.nan,
                "significant": False,
            })
            continue

        dg_on = delta_gap[on_mask]
        dg_off = delta_gap[off_mask]
        stat, p = ttest_ind(dg_on, dg_off, equal_var=False)

        strata_results.append({
            "stratum": label,
            "n_switch_on": int(on_mask.sum()),
            "n_always_off": int(off_mask.sum()),
            "delta_gap_on": float(np.mean(dg_on)),
            "delta_gap_off": float(np.mean(dg_off)),
            "mean_diff": float(np.mean(dg_on) - np.mean(dg_off)),
            "p_value": float(p),
            "significant": bool(p < 0.05),
        })

    results["strata"] = pd.DataFrame(strata_results)
    return results


def analyze_age_at_death(
    X: pd.DataFrame,
    age: pd.Series,
    age_at_death: pd.Series,
    drug_mask: pd.Series,
    drug_name: str,
    clock=None,
) -> dict:
    """mAge-style age-at-death analysis.

    Compares switch-on vs always-off participants on Δage-at-death
    (how much longer they lived vs predicted).
    """
    from .age_clock import MitoAgeClock

    if clock is None:
        clock = MitoAgeClock()
        clock.fit(X, age)

    predicted_age = clock.predict(X)
    age_at_death_gap = age_at_death - predicted_age

    on_gap = age_at_death_gap[drug_mask == 1]
    off_gap = age_at_death_gap[drug_mask == 0]

    if len(on_gap) < 5 or len(off_gap) < 5:
        return {"drug": drug_name, "error": "insufficient samples"}

    stat, p = ttest_ind(on_gap, off_gap, equal_var=False)

    return {
        "drug": drug_name,
        "n_switch_on": int(len(on_gap)),
        "n_always_off": int(len(off_gap)),
        "mean_Δage_at_death_on": float(np.mean(on_gap)),
        "mean_Δage_at_death_off": float(np.mean(off_gap)),
        "mean_diff": float(np.mean(on_gap) - np.mean(off_gap)),
        "p_value": float(p),
        "significant": bool(p < 0.05),
    }


def summarize_drug_effects(results: list[dict]) -> pd.DataFrame:
    """Combine multiple drug analysis results into a summary table."""
    rows = []
    for r in results:
        for _, s in r.get("strata", pd.DataFrame()).iterrows():
            rows.append({
                "drug": r["drug"],
                "stratum": s["stratum"],
                "n_on": s["n_switch_on"],
                "n_off": s["n_always_off"],
                "Δgap_on": f"{s['delta_gap_on']:.2f}",
                "Δgap_off": f"{s['delta_gap_off']:.2f}",
                "diff": f"{s['mean_diff']:.3f}",
                "p": f"{s['p_value']:.4f}",
                "sig": "✓" if s.get("significant") else "",
            })
    return pd.DataFrame(rows)
