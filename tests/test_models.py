"""Tests for hailmary MitoAge Clock prototype."""

import pytest
import numpy as np
import pandas as pd


class TestSyntheticData:
    def test_generate_shapes(self):
        from hailmary.data.synthetic import make_synthetic_dataset
        df = make_synthetic_dataset(n_samples=100, seed=42)
        assert len(df) == 100
        assert "age" in df.columns
        assert "mortality_risk" in df.columns
        assert "drug_metformin" in df.columns

    def test_age_range(self):
        from hailmary.data.synthetic import make_synthetic_dataset
        df = make_synthetic_dataset(n_samples=500, seed=42, age_range=(50, 70))
        assert df["age"].min() >= 50
        assert df["age"].max() <= 70

    def test_drug_prevalence(self):
        from hailmary.data.synthetic import make_synthetic_dataset
        df = make_synthetic_dataset(n_samples=1000, seed=42)
        # Metformin more common in older
        old = df[df["age"] > 65]
        young = df[df["age"] < 50]
        assert old["drug_metformin"].mean() > young["drug_metformin"].mean()


class TestMitoAgeClock:
    def test_fit_predict(self):
        from hailmary.data.synthetic import make_synthetic_dataset
        from hailmary.models.age_clock import MitoAgeClock

        df = make_synthetic_dataset(n_samples=500, seed=42)
        gene_cols = [c for c in df.columns if c.isupper() and "_" not in c]

        clock = MitoAgeClock(cv=3)
        clock.fit(df[gene_cols], df["age"])
        pred = clock.predict(df[gene_cols])

        assert len(pred) == len(df)
        assert np.all(np.isfinite(pred))

    def test_gap(self):
        from hailmary.data.synthetic import make_synthetic_dataset
        from hailmary.models.age_clock import MitoAgeClock

        df = make_synthetic_dataset(n_samples=200, seed=42)
        gene_cols = [c for c in df.columns if c.isupper() and "_" not in c]

        clock = MitoAgeClock(cv=2)
        clock.fit(df[gene_cols], df["age"])
        gap = clock.predict_gap(df[gene_cols], df["age"])

        assert len(gap) == len(df)
        assert np.abs(np.mean(gap)) < 0.5  # unbiased

    def test_feature_selection(self):
        from hailmary.data.synthetic import make_synthetic_dataset
        from hailmary.models.age_clock import MitoAgeClock

        df = make_synthetic_dataset(n_samples=300, seed=42)
        gene_cols = [c for c in df.columns if c.isupper() and "_" not in c]

        clock = MitoAgeClock(l1_ratio=0.9, cv=2)
        clock.fit(df[gene_cols], df["age"])

        assert len(clock.selected_genes_) > 0
        assert len(clock.selected_genes_) < len(gene_cols)


class TestSubsystemClocks:
    def test_fit_predict(self):
        from hailmary.data.synthetic import make_synthetic_dataset
        from hailmary.models.subsystem import MitoSubsystemClocks

        df = make_synthetic_dataset(n_samples=300, seed=42)
        gene_cols = [c for c in df.columns if c.isupper() and "_" not in c]

        clocks = MitoSubsystemClocks()
        clocks.fit(df[gene_cols], df["age"])

        assert len(clocks.clocks) > 0
        preds = clocks.predict_all(df[gene_cols])
        assert preds.shape[1] == len(clocks.clocks)


class TestDrugAnalysis:
    def test_switch_on(self):
        from hailmary.data.synthetic import make_synthetic_dataset
        from hailmary.models.age_clock import MitoAgeClock
        from hailmary.models.drug_analysis import analyze_drug_switch_on

        df = make_synthetic_dataset(n_samples=500, seed=42)
        gene_cols = [c for c in df.columns if c.isupper() and "_" not in c]

        clock = MitoAgeClock(cv=3)
        clock.fit(df[gene_cols], df["age"])

        # Split for two-visit simulation
        n = len(df) // 2
        results = analyze_drug_switch_on(
            df[gene_cols].iloc[:n],
            df[gene_cols].iloc[n:2*n],
            df["age"].iloc[:n],
            df["age"].iloc[n:2*n],
            drug_name="metformin",
            drug_mask=df["drug_metformin"].iloc[n:2*n].astype(bool),
            clock=clock,
        )

        assert "drug" in results
        assert "strata" in results
        assert len(results["strata"]) > 0
