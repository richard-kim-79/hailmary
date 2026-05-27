"""
hailmary CLI — MitoAge Clock prototype runner.

Usage:
    hailmary run          Run full pipeline with synthetic data
    hailmary summary      Print data summary
"""

import sys
import argparse


def cmd_run(args):
    """Run the full MitoAge Clock pipeline on synthetic data."""
    import numpy as np
    from hailmary.data.synthetic import make_synthetic_dataset, train_test_split_by_age
    from hailmary.models.age_clock import MitoAgeClock
    from hailmary.models.subsystem import MitoSubsystemClocks
    from hailmary.models.drug_analysis import (
        analyze_drug_switch_on,
        summarize_drug_effects,
    )
    from hailmary.utils import evaluate_clock, benchmark_clocks
    from hailmary.utils.viz import make_mito_age_figure

    print("=" * 60)
    print("🚀 hailmary — MitoAge Clock Prototype")
    print("=" * 60)

    # ── 1. Generate synthetic data ──
    print("\n[1/5] Generating synthetic Olink NPX data...")
    np.random.seed(42)
    df = make_synthetic_dataset(n_samples=args.n, seed=args.seed)
    print(f"  {len(df)} participants, {len([c for c in df.columns if '_' not in c and c.isupper()])} proteins")

    train, test = train_test_split_by_age(df, seed=args.seed)
    print(f"  Train: {len(train)} | Test: {len(test)}")

    # Gene columns
    gene_cols = [c for c in df.columns if c.isupper() and "_" not in c]

    # ── 2. Train MitoAge Clock ──
    print("\n[2/5] Training MitoAge Clock (ElasticNetCV)...")
    clock = MitoAgeClock(l1_ratio=args.l1_ratio, cv=args.cv)
    clock.fit(train[gene_cols], train["age"])
    train_pred = clock.predict(train[gene_cols])
    test_pred = clock.predict(test[gene_cols])

    train_metrics = evaluate_clock(train["age"], train_pred, "MitoAge (train)")
    test_metrics = evaluate_clock(test["age"], test_pred, "MitoAge (test)")
    print(benchmark_clocks([train_metrics, test_metrics]).to_string(index=False))

    # ── 3. Subsystem Clocks ──
    print("\n[3/5] Training subsystem clocks...")
    sub_clocks = MitoSubsystemClocks()
    sub_clocks.fit(train[gene_cols], train["age"])
    sub_gaps = sub_clocks.predict_gaps(test[gene_cols], test["age"])
    sub_clocks.summary(X=train, y=train["age"])

    # ── 4. Drug Intervention Analysis ──
    print("\n[4/5] Drug switch-on analysis (metformin)...")
    # Simulate two-visit design using half the test set as follow-up
    n_test = len(test)
    n2 = n_test // 2
    test_baseline = test.iloc[:n2].copy()
    test_followup = test.iloc[n2:2*n2].copy()

    metformin_results = analyze_drug_switch_on(
        test_baseline[gene_cols],
        test_followup[gene_cols],
        test_baseline["age"],
        test_followup["age"],
        drug_name="metformin",
        drug_mask=test_followup["drug_metformin"].astype(bool),
        clock=clock,
    )

    ace_results = analyze_drug_switch_on(
        test_baseline[gene_cols],
        test_followup[gene_cols],
        test_baseline["age"],
        test_followup["age"],
        drug_name="ACE_inhibitor",
        drug_mask=test_followup["drug_ace"].astype(bool),
        clock=clock,
    )

    drug_summary = summarize_drug_effects([metformin_results, ace_results])
    print(drug_summary.to_string(index=False))

    # ── 5. Summary results ──
    print("\n[5/5] Results summary")
    print(f"  Test R²:          {test_metrics['R²']:.4f}")
    print(f"  Test MAE:         {test_metrics['MAE']:.2f} years")
    print(f"  Test R:           {test_metrics['R']:.4f}")
    print(f"  Features used:    {len(clock.selected_genes_)}/{len(gene_cols)}")
    print(f"  Top predictor:    {clock.coef_df_.iloc[0]['gene']} ({clock.coef_df_.iloc[0]['coefficient']:.4f})")

    # ── Optional: generate figure ──
    if args.plot:
        print(f"\n  Generating figure: {args.output}/mitoage_report.png")
        clock_results = {
            "y_true": test["age"].values,
            "y_pred": test_pred,
        }
        make_mito_age_figure(
            clock_results,
            sub_gaps,
            drug_summary,
            clock.coef_df_,
            save_path=f"{args.output}/mitoage_report.png",
        )
        print("  Done.")

    print("\n✅ hailmary pipeline complete.")
    return clock, sub_clocks, drug_summary


def cmd_summary(args):
    """Print data summary."""
    from hailmary.data import ALL_GENES, CORE_GENES, SUBSYSTEM_CLOCKS, PROTEIN_PANEL
    print(f"MitoAge Panel: {len(ALL_GENES)} proteins")
    print(f"Core subset:   {len(CORE_GENES)} proteins")
    print(f"Subsystems:    {len(SUBSYSTEM_CLOCKS)}")
    for name, genes in SUBSYSTEM_CLOCKS.items():
        print(f"  {name:25s} {len(genes):3d} genes")
    from collections import Counter
    submito = Counter(info["submito"] for _, _, info in
                      [(g, u, {"submito": s}) for g, u, s, _, _ in [(p[0], p[1], p[2]) for p in PROTEIN_PANEL]])
    print(f"\nSubmitochondrial compartments:")
    for comp, cnt in submito.most_common():
        print(f"  {comp:12s} {cnt:3d}")


def main():
    parser = argparse.ArgumentParser(description="hailmary — MitoAge Clock")
    parser.add_argument("command", choices=["run", "summary"], help="Command")

    # Run args
    parser.add_argument("--n", type=int, default=5000, help="Sample size")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--l1-ratio", type=float, default=0.5, help="ElasticNet L1 ratio")
    parser.add_argument("--cv", type=int, default=5, help="CV folds")
    parser.add_argument("--plot", action="store_true", help="Generate diagnostic figure")
    parser.add_argument("--output", default=".", help="Output directory")

    args = parser.parse_args()

    if args.command == "run":
        cmd_run(args)
    elif args.command == "summary":
        cmd_summary(args)


if __name__ == "__main__":
    main()
