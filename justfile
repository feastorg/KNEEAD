# Fail if the generated indexes are out of date
check:
    python scripts/generate_calculators_index.py
    python scripts/generate_pages_index.py
    git diff --exit-code docs/calculators_index.md docs/pages_index.md

# Build the JupyterLite site and check what it ships (pip install -r requirements-dev.txt)
test:
    python -m pytest -q tests
