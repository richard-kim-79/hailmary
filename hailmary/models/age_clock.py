"""
MitoAge Chronological Age Clock — ElasticNet regression.

Predicts biological age from mitochondrial protein NPX values.
Implements mAge-style ElasticNet with alpha cross-validation.
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import ElasticNetCV, ElasticNet
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline


class MitoAgeClock:
    """MitoAge Clock: predicts biological age from mitochondrial Olink proteins.

    Parameters
    ----------
    l1_ratio : float or list
        ElasticNet mixing parameter(s). 1=Lasso, 0=Ridge.
    alphas : int or list
        Number of alphas to try, or explicit list.
    cv : int
        Cross-validation folds.
    n_jobs : int
        Parallel jobs for CV.
    """

    def __init__(
        self,
        l1_ratio: float | list = 0.5,
        alphas: int | list = 100,
        cv: int = 5,
        n_jobs: int = -1,
    ):
        self.l1_ratio = l1_ratio
        self.alphas = alphas
        self.cv = cv
        self.n_jobs = n_jobs
        self.model = None
        self.scaler = None
        self.feature_names_ = None
        self.selected_genes_ = None
        self.coef_df_ = None

    def fit(self, X: pd.DataFrame, y: pd.Series | np.ndarray):
        """Fit MitoAge Clock.

        Parameters
        ----------
        X : pd.DataFrame
            Protein NPX values (columns=gene symbols).
        y : pd.Series or array
            Chronological age.
        """
        self.feature_names_ = list(X.columns)
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)

        self.model = ElasticNetCV(
            l1_ratio=self.l1_ratio,
            alphas=self.alphas,
            cv=self.cv,
            n_jobs=self.n_jobs,
            random_state=42,
            max_iter=10000,
        )
        self.model.fit(X_scaled, y)

        # Store training data for summary
        self.X_scaled_train_ = X_scaled
        self.y_train_ = np.asarray(y)

        # Track selected features
        if hasattr(X, "columns"):
            coefs = self.model.coef_
            nz = np.abs(coefs) > 1e-8
            self.selected_genes_ = X.columns[nz].tolist()
            self.coef_df_ = pd.DataFrame({
                "gene": X.columns,
                "coefficient": coefs,
                "abs_coef": np.abs(coefs),
            }).sort_values("abs_coef", ascending=False)

        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict biological age.

        Parameters
        ----------
        X : pd.DataFrame
            Protein NPX values.

        Returns
        -------
        y_pred : np.ndarray
            Predicted biological age.
        """
        # Select the feature set the model was fitted on
        X_sub = X[[c for c in self.feature_names_ if c in X.columns]]
        # Fill missing columns with 0 (shouldn't happen with proper data)
        for c in self.feature_names_:
            if c not in X_sub.columns:
                X_sub[c] = 0.0
        X_scaled = self.scaler.transform(X_sub[self.feature_names_])
        return self.model.predict(X_scaled)

    def predict_gap(self, X: pd.DataFrame, age: pd.Series | np.ndarray) -> np.ndarray:
        """Compute age gap = predicted_age - chronological_age.

        Positive = biologically older (aging acceleration).
        Negative = biologically younger (aging deceleration).
        """
        y_pred = self.predict(X)
        return y_pred - np.asarray(age)

    def summary(self):
        """Print model summary."""
        print(f"MitoAge Clock")
        print(f"  R² train:   {self.model.score(self.X_scaled_train_, self.y_train_):.4f}")
        print(f"  Alpha:      {self.model.alpha_:.4f}")
        print(f"  L1 ratio:   {self.model.l1_ratio_:.2f}")
        print(f"  Features:   {len(self.selected_genes_ or [])}/{self.model.coef_.shape[0]}")
        if self.coef_df_ is not None:
            print(f"\n  Top 10 coefficients:")
            for _, r in self.coef_df_.head(10).iterrows():
                print(f"    {r['gene']:12s} {r['coefficient']:+.4f}")
