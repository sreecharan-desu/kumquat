# Contributing

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
```

Before opening a pull request, run the same checks as CI:

```bash
ruff check . && ruff format --check .
mypy bb84_core.py demo.py
pytest -q
```

Notebooks under `notebook/` are executed headless in CI (see `.github/workflows/ci.yml`).
Keep simulations seeded so results stay reproducible, and add a test for any bug fix.
Changes to scientific results or the paper should explain the physics behind them.
