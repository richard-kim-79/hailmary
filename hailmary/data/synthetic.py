"""
Synthetic NPX data generator for MitoAge Clock prototyping.

Generates realistic Olink NPX-like values with:
- Age-dependent trends
- Subsystem-specific aging signals
- Drug intervention effects (metformin, GLP-1, etc.)
- Individual heterogeneity
- Measurement noise
"""

import numpy as np
import pandas as pd
from . import ALL_GENES, CORE_GENES, SUBSYSTEM_CLOCKS


def make_synthetic_dataset(
    n_samples: int = 5000,
    seed: int = 42,
    drug_effect_size: float = 0.3,
    noise_scale: float = 0.15,
    age_range: tuple = (40, 80),
):
    """Generate synthetic Olink NPX data for MitoAge Clock prototyping.

    Parameters
    ----------
    n_samples : int
        Number of synthetic participants.
    seed : int
        Random seed for reproducibility.
    drug_effect_size : float
        Effect size for drug interventions (in NPX units).
    noise_scale : float
        Measurement noise (relative to signal).
    age_range : tuple
        (min_age, max_age) uniform range.

    Returns
    -------
    df : pd.DataFrame
        Columns: [gene_1, ..., gene_N, age, sex, drug_metformin,
                  drug_glp1, drug_ace, drug_simvastatin,
                  has_diabetes, mortality_risk, intrinsic_capacity]
    """
    rng = np.random.default_rng(seed)
    n_genes = len(ALL_GENES)
    from hailmary.data import PANEL_BY_GENE
    gene_to_submito = {g: info["submito"] for g, info in PANEL_BY_GENE.items()}

    # ── Demographics ──
    age = rng.uniform(*age_range, n_samples)
    sex = rng.binomial(1, 0.5, n_samples)

    # ── Baseline NPX (z-score normalized, mean=0, std=1) ──
    X = rng.normal(0, 1, (n_samples, n_genes))

    # ── Age trends per gene (some up, some down with age) ──
    age_coefficients = rng.normal(0, 0.3, n_genes)
    # Subsystem-specific aging slopes
    for subsystem, genes in SUBSYSTEM_CLOCKS.items():
        idx = [ALL_GENES.index(g) for g in genes if g in ALL_GENES]
        slope = rng.normal(-0.05 if "Redox" in subsystem else 0.04, 0.02)
        age_coefficients[idx] = slope + rng.normal(0, 0.02, len(idx))

    # Apply age trends
    age_norm = (age - age.mean()) / age.std()
    X += np.outer(age_norm, age_coefficients)

    # ── Aging acceleration factor (late-life nonlinearity) ──
    # Some individuals age faster biologically
    aging_accel = rng.exponential(0.5, n_samples)
    aging_accel = np.clip(aging_accel, 0, 3)
    # Late-life acceleration: >65 years shows additional drift
    late_life = np.maximum(0, (age - 65) / 10)
    X += np.outer(late_life * aging_accel,
                  rng.normal(0.03, 0.01, n_genes))

    # ── Drugs (prevalence-based) ──
    drug_metformin = rng.binomial(1, 0.08 * (age > 55), n_samples)
    drug_glp1 = rng.binomial(1, 0.04 * (age > 50), n_samples)
    drug_ace = rng.binomial(1, 0.12 * (age > 50), n_samples)
    drug_simvastatin = rng.binomial(1, 0.10 * (age > 45), n_samples)

    # Drug effects — metformin lowers Complex I and GDF15-like signal
    for g in ["NDUFB7", "NDUFS6"]:
        idx = ALL_GENES.index(g)
        X[drug_metformin == 1, idx] -= drug_effect_size

    # GLP-1 lowers GDF15-correlated signal
    gdf15_idx = ALL_GENES.index("CLPP")  # proxy for GDF15-linked
    X[drug_glp1 == 1, gdf15_idx] -= drug_effect_size * 0.7

    # Aspirin/ACE — systemic anti-inflammatory signal (lower IMS redox)
    for g in ["CAT", "PRDX3", "PRDX5"]:
        idx = ALL_GENES.index(g)
        combined = drug_ace | drug_simvastatin
        X[combined == 1, idx] -= drug_effect_size * 0.5

    # ── Comorbidity ──
    has_diabetes = rng.binomial(1, 0.15 * (age > 50), n_samples)
    diabetes_idx = [ALL_GENES.index(g) for g in ["HADH", "BCAT2", "FH"]
                    if g in ALL_GENES]
    X[np.ix_(has_diabetes == 1, diabetes_idx)] += rng.normal(0.2, 0.1, (has_diabetes.sum(), len(diabetes_idx)))

    # ── Mortality risk (ground truth: higher mito dysfunction = higher risk) ──
    mito_dysfunction = X[:, [ALL_GENES.index(g) for g in CORE_GENES
                             if g in ALL_GENES]].mean(axis=1)
    mortality_log_hazard = 0.5 * late_life * aging_accel - 0.3 * mito_dysfunction
    mortality_log_hazard += rng.normal(0, 0.3, n_samples)
    mortality_risk = 1 / (1 + np.exp(-mortality_log_hazard))

    # ── Intrinsic Capacity (composite functional score) ──
    ic_score = 100 - 0.8 * age + 2 * (mito_dysfunction * 30) + rng.normal(0, 8, n_samples)
    ic_score = np.clip(ic_score, 0, 100)

    # ── Assemble DataFrame ──
    gene_cols = {g: X[:, i] for i, g in enumerate(ALL_GENES)}
    df = pd.DataFrame(gene_cols)
    df["age"] = age
    df["age_norm"] = age_norm
    df["sex"] = sex
    df["drug_metformin"] = drug_metformin.astype(int)
    df["drug_glp1"] = drug_glp1.astype(int)
    df["drug_ace"] = drug_ace.astype(int)
    df["drug_simvastatin"] = drug_simvastatin.astype(int)
    df["has_diabetes"] = has_diabetes.astype(int)
    df["aging_accel"] = aging_accel
    df["mortality_risk"] = mortality_risk
    df["mortality_log_hazard"] = mortality_log_hazard
    df["intrinsic_capacity"] = ic_score

    return df


def train_test_split_by_age(df, test_size=0.2, seed=42):
    """Stratified split by age decade to preserve age distribution."""
    from sklearn.model_selection import train_test_split as sk_split

    age_bins = pd.cut(df["age"], bins=np.arange(35, 90, 10))
    train_idx, test_idx = sk_split(
        np.arange(len(df)),
        test_size=test_size,
        random_state=seed,
        stratify=age_bins,
    )
    return df.iloc[train_idx], df.iloc[test_idx]
