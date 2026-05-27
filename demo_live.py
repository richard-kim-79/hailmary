#!/usr/bin/env python3
"""
MitoAge Clock — Live Demo
Fully working end-to-end demonstration.

Usage:
    cd hailmary && PYTHONPATH=. python3 demo_live.py
"""

import sys, os, warnings, time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# Apple SD Gothic Neo for Korean (macOS)
for f in fm.fontManager.ttflist:
    if 'Apple SD Gothic Neo' in f.name:
        plt.rcParams['font.family'] = f.name
        break

warnings.filterwarnings('ignore')

print("=" * 60)
print("🧬  MitoAge Clock — Live Demo")
print("=" * 60)

# ── Step 1: Generate Synthetic Data ──
print("\n[1/5] Generating synthetic Olink NPX data...")
sys.path.insert(0, '.')
from hailmary.data.synthetic import make_synthetic_dataset, train_test_split_by_age
from hailmary.models.age_clock import MitoAgeClock
from hailmary.models.subsystem import MitoSubsystemClocks
from hailmary.utils import evaluate_clock

t0 = time.time()

df = make_synthetic_dataset(n_samples=5000, seed=42)
print(f"      {len(df)} participants, {len([c for c in df.columns if c not in ['age','age_norm','sex','drug_metformin','drug_glp1','drug_ace','drug_simvastatin','has_diabetes','aging_accel','mortality_risk','mortality_log_hazard','intrinsic_capacity']])} protein features")

# ── Step 2: Train/Test Split ──
print("\n[2/5] Splitting train/test (80/20, stratified by age decade)...")
train, test = train_test_split_by_age(df, test_size=0.2, seed=42)
print(f"      Train: {len(train)} | Test: {len(test)}")

# Protein features only
gene_cols = [c for c in df.columns
             if c not in ['age','age_norm','sex','drug_metformin','drug_glp1',
                         'drug_ace','drug_simvastatin','has_diabetes',
                         'aging_accel','mortality_risk','mortality_log_hazard',
                         'intrinsic_capacity']]
X_train = train[gene_cols]
y_train = train['age']
X_test = test[gene_cols]
y_test = test['age']

# ── Step 3: Train MitoAge Clock ──
print("\n[3/5] Training MitoAge Clock (ElasticNetCV, 5-fold CV)...")

clock = MitoAgeClock(l1_ratio=[0.1, 0.3, 0.5, 0.7, 0.9], alphas=50, cv=5, n_jobs=-1)
clock.fit(X_train, y_train)
print(f"      ✓ Done in {time.time()-t0:.1f}s")

clock.summary()

# ── Step 4: Predict & Evaluate ──
print("\n[4/5] Evaluating on test set...")
y_pred_train = clock.predict(X_train)
y_pred_test = clock.predict(X_test)
gap_test = clock.predict_gap(X_test, y_test)

train_metrics = evaluate_clock(y_train, y_pred_train, "Train")
test_metrics = evaluate_clock(y_test, y_pred_test, "Test")

from hailmary.utils import benchmark_clocks
table = benchmark_clocks([train_metrics, test_metrics])
print(f"\n      Performance:")
for _, r in table.iterrows():
    print(f"      {r['name']:6s} | R={r['R']:.4f} | R²={r['R²']:.4f} | MAE={r['MAE']:.2f}y | RMSE={r['RMSE']:.2f}y")

# ── Step 5: Subsystem Clocks ──
print("\n[5/5] Training subsystem-specific clocks...")
subsystem = MitoSubsystemClocks()
subsystem.fit(X_train, y_train)
print(f"      {len(subsystem.clocks)} subsystems trained")

# Gap correlation between subsystems
gaps_df = subsystem.predict_gaps(X_test, y_test)
print(f"\n      Subsystem Age Gaps (mean ± std):")
for name in gaps_df.columns:
    mean_gap = gaps_df[name].mean()
    std_gap = gaps_df[name].std()
    print(f"      {name:20s}  {mean_gap:+.3f} ± {std_gap:.3f} years")

# ── Generate Figures ──
print("\n📊  Generating visualizations...")
os.makedirs('demo_output', exist_ok=True)

# Figure 1: Predicted vs Actual
fig, axes = plt.subplots(1, 3, figsize=(16, 5))
fig.patch.set_facecolor('#0f172a')

for ax in axes:
    ax.set_facecolor('#1e293b')
    ax.tick_params(colors='#94a3b8')
    for spine in ax.spines.values():
        spine.set_color('#334155')

# Plot 1: Train
ax = axes[0]
ax.scatter(y_train, y_pred_train, alpha=0.3, s=8, c='#3b82f6', edgecolors='none')
ax.plot([30, 90], [30, 90], '--', color='#ef4444', lw=1.5, alpha=0.7)
ax.set_xlabel('Actual Age (years)', color='#e2e8f0')
ax.set_ylabel('Predicted Age (years)', color='#e2e8f0')
ax.set_title(f'Train  (R²={train_metrics["R²"]:.4f}, MAE={train_metrics["MAE"]:.1f}y)',
             color='#e2e8f0', fontweight='bold')
ax.set_xlim(35, 85); ax.set_ylim(35, 85)
ax.text(0.95, 0.05, f'n={len(y_train)}', transform=ax.transAxes,
        color='#94a3b8', ha='right', va='bottom', fontsize=9)

# Plot 2: Test
ax = axes[1]
sc = ax.scatter(y_test, y_pred_test, c=gap_test, cmap='RdBu_r', alpha=0.5, s=12,
                edgecolors='none', vmin=-5, vmax=5)
ax.plot([30, 90], [30, 90], '--', color='#ef4444', lw=1.5, alpha=0.7)
ax.set_xlabel('Actual Age (years)', color='#e2e8f0')
ax.set_ylabel('Predicted Age (years)', color='#e2e8f0')
ax.set_title(f'Test   (R²={test_metrics["R²"]:.4f}, MAE={test_metrics["MAE"]:.1f}y)',
             color='#e2e8f0', fontweight='bold')
ax.set_xlim(35, 85); ax.set_ylim(35, 85)
cbar = plt.colorbar(sc, ax=ax, shrink=0.7)
cbar.set_label('Age Gap (years)', color='#94a3b8')
cbar.ax.yaxis.set_tick_params(color='#94a3b8')
for label in cbar.ax.get_yticklabels():
    label.set_color('#94a3b8')
ax.text(0.95, 0.05, f'n={len(y_test)}', transform=ax.transAxes,
        color='#94a3b8', ha='right', va='bottom', fontsize=9)

# Plot 3: Age gap distribution
ax = axes[2]
ax.hist(gap_test, bins=40, color='#3b82f6', alpha=0.7, edgecolor='none')
ax.axvline(0, color='#ef4444', ls='--', lw=1.5, alpha=0.7)
ax.set_xlabel('Age Gap (Predicted - Actual, years)', color='#e2e8f0')
ax.set_ylabel('Count', color='#e2e8f0')
ax.set_title(f'Age Gap Distribution\nμ={gap_test.mean():+.2f}y  σ={gap_test.std():.2f}y',
             color='#e2e8f0', fontweight='bold')
ax.text(0.95, 0.95, f'MAE={test_metrics["MAE"]:.2f}y', transform=ax.transAxes,
        color='#22c55e', ha='right', va='top', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('demo_output/01_prediction_performance.png', dpi=150, bbox_inches='tight',
            facecolor='#0f172a')
plt.close()
print("      ✓ 01_prediction_performance.png")

# Figure 2: Top coefficients
fig, ax = plt.subplots(figsize=(10, 6))
fig.patch.set_facecolor('#0f172a')
ax.set_facecolor('#1e293b')
ax.tick_params(colors='#94a3b8')
for spine in ax.spines.values():
    spine.set_color('#334155')

top_coef = clock.coef_df_.head(20)
colors = ['#ef4444' if c < 0 else '#3b82f6' for c in top_coef['coefficient']]
bars = ax.barh(range(len(top_coef)), top_coef['coefficient'], color=colors, height=0.6)
ax.set_yticks(range(len(top_coef)))
ax.set_yticklabels(top_coef['gene'], fontsize=9)
ax.invert_yaxis()
ax.axvline(0, color='#64748b', lw=1)
ax.set_xlabel('Coefficient (NPX → Age)', color='#e2e8f0')
ax.set_title('Top 20 Predictive Mitochondrial Proteins', color='#e2e8f0', fontweight='bold')

# Color legend
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor='#3b82f6', label='Positive (↑ age with ↑ NPX)'),
                   Patch(facecolor='#ef4444', label='Negative (↓ age with ↑ NPX)')]
ax.legend(handles=legend_elements, loc='lower right', facecolor='#1e293b',
          labelcolor='#e2e8f0', edgecolor='#334155')

plt.tight_layout()
plt.savefig('demo_output/02_top_coefficients.png', dpi=150, bbox_inches='tight',
            facecolor='#0f172a')
plt.close()
print("      ✓ 02_top_coefficients.png")

# Figure 3: Drug effects on age gap
print("\n💊  Analyzing drug effects...")
drug_results = {}
for drug in ['metformin', 'glp1', 'ace', 'simvastatin']:
    col = f'drug_{drug}'
    if col in test.columns:
        on = test[test[col] == 1]
        off = test[test[col] == 0]
        if len(on) > 10:
            on_gap = clock.predict_gap(on[gene_cols], on['age'])
            off_gap = clock.predict_gap(off[gene_cols], off['age'])
            drug_results[drug] = {
                'on_mean': on_gap.mean(), 'on_std': on_gap.std(), 'n_on': len(on),
                'off_mean': off_gap.mean(), 'off_std': off_gap.std(), 'n_off': len(off),
                'delta': on_gap.mean() - off_gap.mean(),
            }

fig, ax = plt.subplots(figsize=(8, 4.5))
fig.patch.set_facecolor('#0f172a')
ax.set_facecolor('#1e293b')
ax.tick_params(colors='#94a3b8')
for spine in ax.spines.values():
    spine.set_color('#334155')

drug_names = list(drug_results.keys())
x = np.arange(len(drug_names))
width = 0.35

off_means = [drug_results[d]['off_mean'] for d in drug_names]
off_stds = [drug_results[d]['off_std'] for d in drug_names]
on_means = [drug_results[d]['on_mean'] for d in drug_names]
on_stds = [drug_results[d]['on_std'] for d in drug_names]

ax.bar(x - width/2, off_means, width, yerr=off_stds, label='Not taking',
       color='#64748b', alpha=0.7, capsize=3)
ax.bar(x + width/2, on_means, width, yerr=on_stds, label='Taking',
       color='#22c55e', alpha=0.8, capsize=3)

ax.set_xticks(x)
ax.set_xticklabels([d.title() for d in drug_names], fontsize=10)
ax.set_ylabel('Mean Age Gap (years)', color='#e2e8f0')
ax.set_title('Drug Effects on Biological Age', color='#e2e8f0', fontweight='bold')
ax.axhline(0, color='#ef4444', ls='--', lw=1, alpha=0.5)
ax.legend(facecolor='#1e293b', labelcolor='#e2e8f0', edgecolor='#334155')

# Add delta annotations
for i, d in enumerate(drug_names):
    delta = drug_results[d]['delta']
    ax.annotate(f'{delta:+.2f}y', (x[i] + width/2, on_means[i] + on_stds[i] + 0.3),
                ha='center', fontsize=9, color='#22c55e' if delta < 0 else '#ef4444',
                fontweight='bold')

plt.tight_layout()
plt.savefig('demo_output/03_drug_effects.png', dpi=150, bbox_inches='tight',
            facecolor='#0f172a')
plt.close()
print("      ✓ 03_drug_effects.png")

# Figure 4: Age gap vs age (checking bias)
fig, ax = plt.subplots(figsize=(8, 5))
fig.patch.set_facecolor('#0f172a')
ax.set_facecolor('#1e293b')
ax.tick_params(colors='#94a3b8')
for spine in ax.spines.values():
    spine.set_color('#334155')

ax.scatter(y_test, gap_test, alpha=0.4, s=10, c='#3b82f6', edgecolors='none')
# Trend line
z = np.polyfit(y_test, gap_test, 1)
p = np.poly1d(z)
x_sorted = np.sort(y_test)
ax.plot(x_sorted, p(x_sorted), '-', color='#ef4444', lw=2, alpha=0.8,
        label=f'Trend: slope={z[0]:.3f} ({"biased" if abs(z[0])>0.05 else "OK"})')
ax.axhline(0, color='#64748b', ls='--', lw=1, alpha=0.4)
ax.set_xlabel('Chronological Age (years)', color='#e2e8f0')
ax.set_ylabel('Age Gap (years)', color='#e2e8f0')
ax.set_title('Age Gap vs. Chronological Age', color='#e2e8f0', fontweight='bold')
ax.legend(facecolor='#1e293b', labelcolor='#e2e8f0', edgecolor='#334155')

plt.tight_layout()
plt.savefig('demo_output/04_age_bias_check.png', dpi=150, bbox_inches='tight',
            facecolor='#0f172a')
plt.close()
print("      ✓ 04_age_bias_check.png")

# Figure 5: Subsystem clock heatmap
fig, ax = plt.subplots(figsize=(9, 5))
fig.patch.set_facecolor('#0f172a')
ax.set_facecolor('#1e293b')

gap_corr = gaps_df.corr()
im = ax.imshow(gap_corr, cmap='RdBu_r', vmin=-1, vmax=1, aspect='auto')
ax.set_xticks(range(len(gap_corr.columns)))
ax.set_yticks(range(len(gap_corr.columns)))
ax.set_xticklabels(gap_corr.columns, rotation=45, ha='right', fontsize=8, color='#e2e8f0')
ax.set_yticklabels(gap_corr.columns, fontsize=8, color='#e2e8f0')
ax.set_title('Subsystem Clock Age Gap Correlations', color='#e2e8f0', fontweight='bold')

# Add correlation values
for i in range(len(gap_corr.columns)):
    for j in range(len(gap_corr.columns)):
        val = gap_corr.iloc[i, j]
        ax.text(j, i, f'{val:.2f}', ha='center', va='center', fontsize=7,
                color='white' if abs(val) > 0.5 else '#94a3b8')

cbar = plt.colorbar(im, ax=ax, shrink=0.6)
cbar.set_label('Pearson R', color='#94a3b8')
cbar.ax.yaxis.set_tick_params(color='#94a3b8')
for label in cbar.ax.get_yticklabels():
    label.set_color('#94a3b8')

plt.tight_layout()
plt.savefig('demo_output/05_subsystem_correlations.png', dpi=150, bbox_inches='tight',
            facecolor='#0f172a')
plt.close()
print("      ✓ 05_subsystem_correlations.png")

# ── Summary Report ──
elapsed = time.time() - t0
print(f"\n{'=' * 60}")
print(f"✅  Demo Complete!  ({elapsed:.1f}s total)")
print(f"{'=' * 60}")
print(f"""
Key Findings:
  • MitoAge Clock predicts biological age with R²={test_metrics['R²']:.4f}, MAE={test_metrics['MAE']:.1f}y
  • {len(clock.selected_genes_)}/{len(gene_cols)} proteins selected by ElasticNet
  • Top predictor: {clock.coef_df_.iloc[0]['gene']} (coef={clock.coef_df_.iloc[0]['coefficient']:+.4f})
  • {len(subsystem.clocks)} subsystem clocks trained

Drug effects on biological age:
""")
for d in drug_names:
    r = drug_results[d]
    direction = 'younger' if r['delta'] < 0 else 'older'
    print(f"  • {d.title():12s}: Δ={r['delta']:+.3f}y ({direction})  [n_on={r['n_on']}, n_off={r['n_off']}]")

print(f"""
Output files:
  demo_output/01_prediction_performance.png   — Predicted vs actual, age gap distribution
  demo_output/02_top_coefficients.png          — Top 20 predictive proteins
  demo_output/03_drug_effects.png              — Drug intervention effects
  demo_output/04_age_bias_check.png            — Age gap vs chronological age
  demo_output/05_subsystem_correlations.png    — Subsystem clock correlations
""")
