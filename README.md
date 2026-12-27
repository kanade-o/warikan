# warikan

Splits shared expenses in whole yen and works out who pays whom.

```bash
pip install -e .
warikan example.csv
```

The CSV has three columns: `payer`, `amount` and `participants` (names separated by `;`).

## CI

| Workflow | Purpose |
|---|---|
| `test.yml` | Runs pytest and fails if coverage drops below 90% |
| `lint.yml` | Checks code issues and formatting with Ruff |
| `docs.yml` | Runs the docstring examples, then builds the API documentation with pdoc |
