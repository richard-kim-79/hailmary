"""
MitoAge Subsystem Clocks — decompose mitochondrial aging into functional subsystems.

Follows mAge's approach: train separate ElasticNet clocks for each functional subsystem
(Complex I, OXPHOS, Redox, TCA/FAO, Mito QC, Apoptosis/Mitophagy).
"""

import numpy as np
import pandas as pd
from sklearn.metrics import r2_score
from .age_clock import MitoAgeClock
from ..data import CORE_GENES, SUBSYSTEM_CLOCKS


class MitoSubsystemClocks:
    """Decompose mitochondrial aging into functional subsystem clocks.

    Each subsystem has its own ElasticNet clock trained only on its genes.
    """

    def __init__(self, subsystems: dict[str, set] | None = None):
        self.subsystems = subsystems or SUBSYSTEM_CLOCKS
        self.clocks: dict[str, MitoAgeClock] = {}
        self.metrics_: dict = {}

    def fit(self, X: pd.DataFrame, y: pd.Series):
        """Train a separate clock for each subsystem."""
        available_genes = set(X.columns)
        for name, genes in self.subsystems.items():
            usable = sorted(genes & available_genes)
            if len(usable) < 3:
                print(f"  Skipping {name}: only {len(usable)} genes available")
                continue

            X_sub = X[usable]
            clock = MitoAgeClock(l1_ratio=0.5, cv=3)
            clock.fit(X_sub, y)
            self.clocks[name] = clock

        return self

    def predict_all(self, X: pd.DataFrame) -> pd.DataFrame:
        """Predict biological age for all subsystem clocks.

        Returns DataFrame with columns = subsystem names.
        """
        results = {}
        for name, clock in self.clocks.items():
            feat = [g for g in clock.feature_names_ if g in X.columns]
            if not feat:
                results[name] = np.nan * np.ones(len(X))
            else:
                results[name] = clock.predict(X[feat])
        return pd.DataFrame(results)

    def predict_gaps(self, X: pd.DataFrame, age: pd.Series) -> pd.DataFrame:
        """Compute age gaps (predicted - chronological) for all subsystems."""
        preds = self.predict_all(X)
        gaps = preds.subtract(np.asarray(age), axis=0)
        return gaps

    def summary(self, X=None, y=None):
        """Print subsystem clock performance summary."""
        print(f"{'Subsystem':25s} {'R²':8s} {'Genes':6s} {'Top gene':12s} {'Coef':8s}")
        print("-" * 65)
        for name, clock in self.clocks.items():
            r2 = 0.0
            if X is not None and y is not None:
                pred = clock.predict(X[clock.feature_names_])
                r2 = 1 - np.sum((y - pred)**2) / np.sum((y - y.mean())**2)
            top = clock.coef_df_.iloc[0] if len(clock.coef_df_) > 0 else None
            top_gene = top["gene"] if top is not None else "-"
            top_coef = f"{top['coefficient']:.4f}" if top is not None else "-"
            n_genes = len(clock.selected_genes_)
            print(f"{name:25s} {r2:<8.4f} {n_genes:<6d} {top_gene:12s} {top_coef:>8s}")
