# Contributing to CATERYA Framework v2.0

Terima kasih telah berkontribusi! / Thank you for contributing!

## Development Setup

```bash
git clone https://github.com/CateryaTech/caterya-framework.git
cd caterya-framework

# Configure git identity
git config user.name "Ary HH (Caterya Tech)"
git config user.email "aryhharyanto@proton.me"

# Install dev dependencies
pip install -e ".[dev,all]"
pre-commit install

# Run tests
pytest tests/ -v
```

## How to Add a New Metric (Plugin)

1. Create your metric class inheriting from `BaseCATERYAPlugin`
2. Provide a `physics_mapping` string explaining the physics analog
3. Register via `pyproject.toml` entry points
4. Add tests in `tests/`

```python
from caterya.plugins import BaseCATERYAPlugin

class MyFairnessMetric(BaseCATERYAPlugin):
    name = "my_fairness_metric"
    version = "1.0.0"
    physics_mapping = "Inspired by Lagrangian mechanics: optimal fairness path"

    async def enrich(self, result, inp):
        # Add your metric to result
        result.metadata["my_metric"] = 0.85
```

## Physics Mapping Requirement

Every metric in CATERYA must have a physics analog. This is not dogma — it is a
discipline that forces us to think deeply about what we are measuring and why.

Good physics mappings:

- "Lyapunov stability → decision robustness under perturbation"
- "Shannon entropy → diversity of representation"
- "Noether's theorem → symmetry implies conservation of fairness"

## Bahasa Indonesia Support

Dokumentasi dan contoh kode dalam Bahasa Indonesia sangat disambut!
PR untuk terjemahan docs atau contoh Bahasa Indonesia akan diprioritaskan.

## Code of Conduct

This project follows the [Contributor Covenant](https://www.contributor-covenant.org/).
We especially commit to: anti-discrimination, open science, and Global South inclusion.

## License

By contributing, you agree your contributions will be licensed under Apache 2.0 + Patent Grant.
