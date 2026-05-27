# Contributing to hailmary

Thanks for your interest in improving the MitoAge Clock! 🧬

## Ways to Contribute

### 🐛 Bug Reports
Open an issue using the Bug Report template. Include:
- Full traceback and minimal reproduction code
- Python version and installed packages
- Synthetic vs. real data? Which parameters?

### 💡 Feature Requests & Discussions
Open a Feature Request or Discussion issue. Scientific depth is appreciated — include references where relevant.

### 🔧 Pull Requests

1. **Fork** the repo
2. **Create a branch**: `git checkout -b feature/your-feature-name`
3. **Code**: Follow existing patterns (NumPy-style docstrings, type hints)
4. **Test**: Run `pytest tests/` and `python3 demo_live.py`
5. **Commit**: Clear, descriptive commit messages
6. **Push**: `git push origin feature/your-feature-name`
7. **Open a PR** using the PR template

## Code Style

- Python 3.10+ with type hints
- NumPy-style docstrings for public APIs
- `sklearn`-compatible class interface (`.fit()`, `.predict()`)
- `snake_case` for functions/variables, `PascalCase` for classes

## Development Setup

```bash
git clone https://github.com/richard-kim-79/hailmary
cd hailmary
python -m venv venv
source venv/bin/activate
pip install -e .
pip install pytest
```

## Testing

```bash
# All tests
pytest tests/ -v

# With coverage
pip install pytest-cov
pytest tests/ --cov=hailmary -v
```

## Commit Convention

Prefix commit messages with type:
- `feat:` — new feature
- `fix:` — bug fix
- `docs:` — documentation
- `refactor:` — code refactoring
- `test:` — testing
- `ci:` — CI/CD changes
- `chore:` — maintenance tasks

## Questions?

Open a Discussion issue — we're happy to help!
