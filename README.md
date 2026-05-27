# hailmary — MitoAge Clock 🧬

[![CI](https://github.com/richard-kim-79/hailmary/actions/workflows/ci.yml/badge.svg)](https://github.com/richard-kim-79/hailmary/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](pyproject.toml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.XXXXXXX.svg)](https://doi.org/10.5281/zenodo.XXXXXXX)

Mitochondrial biological age clock from plasma proteomics.

Trains ElasticNetCV clocks on 143 MitoCarta 3.0 proteins (detectable on Olink Explore 3k panels) to predict biological age, decompose aging into subsystem-specific signals (Complex I, OXPHOS, Redox, TCA/FAO, Mito QC), and evaluate drug interventions.

## 🧬 Features

- **MitoAge Clock** — ElasticNetCV-based biological age prediction from mitochondrial proteomics
- **Subsystem Decomposition** — 9 functional subsystem clocks (Complex I, V, OXPHOS, TCA/FAO, Redox/Antioxidant, Mito QC, Apoptosis/Mitophagy, FeS/Heme, Mito Gene Expression)
- **Drug Intervention Analysis** — Switch-on design for metformin, GLP-1, ACEi, statins
- **Synthetic Data Generator** — Realistic Olink NPX proxy data with age trends, drug effects, and comorbidities
- **Full Test Suite** — pytest with coverage for all core models

## 📊 Performance (synthetic data)

| Metric | Train | Test |
|--------|------:|-----:|
| R² | 0.889 | **0.894** |
| MAE | 3.04 y | **3.05 y** |
| RMSE | 3.83 y | 3.79 y |
| Features selected | 145/152 | — |

Drug effects on biological age (synthetic cohort, n=5,000):

| Drug | Δ Age Gap | Direction |
|:-----|:--------:|:----------|
| GLP-1 | **−1.27 y** | Younger |
| ACE inhibitor | **−1.10 y** | Younger |
| Simvastatin | −0.72 y | Younger |
| Metformin | −0.55 y | Younger |

## 🚀 Quick Start

```bash
# Clone and install
git clone https://github.com/YOUR_USERNAME/hailmary
cd hailmary
pip install -e .

# Run full pipeline with synthetic data
python -m hailmary run --n 5000 --plot

# Run the live demo (no CLI bugs)
cd hailmary && PYTHONPATH=. python3 demo_live.py
```

### 🐳 Docker

```bash
docker compose up
# or
docker build -t hailmary .
docker run --rm -v $(pwd)/output:/app/demo_output hailmary
```

### Or use the Python API

```python
from hailmary.data.synthetic import make_synthetic_dataset, train_test_split_by_age
from hailmary.models.age_clock import MitoAgeClock

df = make_synthetic_dataset(n_samples=5000, seed=42)
gene_cols = [c for c in df.columns if c not in ['age','sex','drug_metformin','drug_glp1',
                                                  'drug_ace','drug_simvastatin','has_diabetes',
                                                  'aging_accel','mortality_risk','mortality_log_hazard',
                                                  'intrinsic_capacity']]
train, test = train_test_split_by_age(df)
X_train, y_train = train[gene_cols], train['age']
X_test, y_test = test[gene_cols], test['age']

clock = MitoAgeClock()
clock.fit(X_train, y_train)
clock.summary()

# Age gap
gaps = clock.predict_gap(X_test, y_test)
print(f"Mean gap: {gaps.mean():+.2f}y")
```

## 📁 Project Structure

```
hailmary/
├── hailmary/
│   ├── __init__.py
│   ├── __main__.py           # CLI entry (experimental)
│   ├── data/
│   │   ├── __init__.py       # 143-protein MitoCarta panel
│   │   └── synthetic.py      # Synthetic NPX data generator
│   ├── models/
│   │   ├── age_clock.py      # MitoAge Clock (ElasticNetCV)
│   │   ├── subsystem.py      # 9 subsystem-specific clocks
│   │   └── drug_analysis.py  # Drug switch-on analysis
│   └── utils/
│       ├── __init__.py       # Evaluation metrics (R², RMSE, MAE, C-index)
│       └── viz.py            # Diagnostic plots
├── config/
│   └── default.yaml          # Pipeline configuration (in progress)
├── tests/
│   └── test_models.py        # Unit tests
├── notebooks/                # Analysis notebooks
├── demo_live.py              # Live demo script
├── demo_output/              # Generated demo charts
├── pyproject.toml
└── README.md
```

## 🔬 Background

### Biological Age from Mitochondrial Proteomics

The MitoAge Clock is inspired by the **mAge framework** (Abudayyeh, Gootenberg, Gladyshev et al., 2026), which showed that:

1. Proteomic clocks can predict biological age at **organ/cell-type resolution**
2. **Drug interventions** (metformin, GLP-1, ACEi, statins) shift biological age
3. **GDF15** is the #1 predictor of all-cause mortality among circulating proteins

hailmary extends this to **mitochondria-specific aging** by leveraging MitoCarta 3.0's 1,136 mitochondrial proteins, of which **143 are detectable on Olink Explore 3k** panels.

### Key References

- **mAge Framework**: Abudayyeh, Gootenberg, Gladyshev et al. (2026) *A Multimodal Framework for Organ- and Cell-Resolved Biological Aging*. medRxiv.
- **Olink Proteomics of Aging**: Sun et al. (2023) *Plasma proteomic signatures of ageing*. Nature, 624, 164–172.
- **MitoCarta 3.0**: Rath et al. (2021) *Nucleic Acids Res.*, 49, D1541–D1547.
- **Tau-NDUFS3-RET**: Li et al. (2026) *Tau directly binds mitochondrial Complex I to drive neurodegeneration*. bioRxiv.
- **Mitochondrial Aging**: Picard et al. (2018) *An energetic view of ageing*. Nature Metabolism.

## 📝 License

MIT

## 🤝 Contributing

Contributions welcome! Areas needing work:
- [ ] Olink real data import & validation
- [ ] Age-bias correction (post-hoc linear adjustment)
- [ ] Multi-testing correction (FDR) in drug analysis
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] Docker container for reproducibility
