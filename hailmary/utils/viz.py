"""
Visualization utilities for MitoAge Clock.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_style("whitegrid")


def plot_age_prediction(y_true, y_pred, ax=None, title="MitoAge Prediction"):
    """Scatter plot: predicted vs chronological age."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(6, 6))

    ax.scatter(y_true, y_pred, alpha=0.3, s=10)
    lims = [min(y_true.min(), y_pred.min()), max(y_true.max(), y_pred.max())]
    ax.plot(lims, lims, "k--", alpha=0.5, label="y=x")
    ax.set_xlabel("Chronological Age")
    ax.set_ylabel("Predicted Biological Age")

    r = np.corrcoef(y_true, y_pred)[0, 1]
    mae = np.mean(np.abs(y_true - y_pred))
    ax.set_title(f"{title}\nR={r:.3f}  MAE={mae:.2f}yr")
    ax.legend()
    return ax


def plot_age_gap_distribution(gaps, drug_on_mask, drug_name="metformin", ax=None):
    """Plot age gap distribution: switch-on vs always-off."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(8, 4))

    sns.kdeplot(gaps[drug_on_mask], label=f"{drug_name} ON", fill=True, alpha=0.4, ax=ax)
    sns.kdeplot(gaps[~drug_on_mask], label="Always OFF", fill=True, alpha=0.3, ax=ax)
    ax.axvline(0, color="gray", linestyle="--", alpha=0.5)
    ax.set_xlabel("Δgap (predicted − chronological)")
    ax.set_title(f"Age Gap Distribution: {drug_name}")
    ax.legend()
    return ax


def plot_subsystem_heatmap(gaps_df: pd.DataFrame, ax=None):
    """Heatmap of subsystem-specific age gaps."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 6))

    corr = gaps_df.corr()
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r",
                center=0, ax=ax, cbar_kws={"label": "Correlation"})
    ax.set_title("Subsystem Clock Age Gap Correlations")
    plt.xticks(rotation=45, ha="right")
    return ax


def plot_feature_importance(coef_df: pd.DataFrame, top_n=20, ax=None):
    """Bar plot of top N feature coefficients."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(8, 6))

    top = coef_df.head(top_n).sort_values("coefficient")
    colors = ["#e74c3c" if c < 0 else "#3498db" for c in top["coefficient"]]
    ax.barh(top["gene"], top["coefficient"], color=colors)
    ax.axvline(0, color="gray", linestyle="-", alpha=0.4)
    ax.set_xlabel("Coefficient (positive = aging ↑)")
    ax.set_title(f"Top {top_n} MitoAge Clock Features")
    return ax


def plot_drug_strata(results_df: pd.DataFrame, ax=None):
    """Bar plot: drug effect across age strata."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(8, 4))

    strata = results_df.copy()
    strata["diff_val"] = pd.to_numeric(strata["diff"], errors="coerce")
    strata["sig"] = strata["sig"] == "✓"

    colors = ["#2ecc71" if s else "#95a5a6" for s in strata["sig"]]
    ax.bar(strata["stratum"], strata["diff_val"], color=colors, alpha=0.8)
    ax.axhline(0, color="gray", linestyle="--", alpha=0.5)
    ax.set_ylabel("Δgap difference (on − off)")
    ax.set_title(f"Drug Effect by Age Stratum: {strata['drug'].iloc[0]}")
    return ax


def make_mito_age_figure(
    clock_results: dict,
    subsystem_gaps: pd.DataFrame,
    drug_results: pd.DataFrame,
    coef_df: pd.DataFrame,
    save_path: str | None = None,
):
    """Comprehensive MitoAge Clock diagnostic figure (4 panels)."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 12))

    plot_age_prediction(
        np.array(clock_results["y_true"]),
        np.array(clock_results["y_pred"]),
        ax=axes[0, 0],
    )
    plot_feature_importance(coef_df, top_n=15, ax=axes[0, 1])
    plot_subsystem_heatmap(subsystem_gaps, ax=axes[1, 0])
    plot_drug_strata(drug_results, ax=axes[1, 1])

    plt.suptitle("MitoAge Clock — Diagnostic Report", fontsize=16, y=1.02)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")

    return fig
