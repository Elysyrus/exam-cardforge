# PyPI Publishing

This project is prepared for PyPI Trusted Publishing from GitHub Actions.

## Package name

The intended package name is:

```text
exam-cardforge
```

## Local build check

```bash
python -m pip install build twine
python -m build
python -m twine check dist/*
```

## Trusted Publisher setup

In PyPI, configure a Trusted Publisher with:

- Owner: `Elysyrus`
- Repository name: `exam-cardforge`
- Workflow name: `publish.yml`
- Environment name: `pypi`

After that, run the `Publish to PyPI` workflow manually from GitHub Actions. It will build the package and upload it to PyPI without storing a PyPI API token in the repository.

## Manual upload fallback

If Trusted Publishing is not configured, use a PyPI API token locally:

```bash
python -m pip install build twine
python -m build
python -m twine upload dist/*
```

Do not commit API tokens or `.pypirc` files.
