# Installation

Exam Cardforge requires Python 3.10 or newer.

## Install from PyPI

After the package is published:

```bash
python -m pip install exam-cardforge
```

Check the command:

```bash
exam-cardforge --help
```

## Install from GitHub

Use this before the PyPI package is available:

```bash
python -m pip install "exam-cardforge @ git+https://github.com/Elysyrus/exam-cardforge.git"
```

## Install for development

```bash
git clone https://github.com/Elysyrus/exam-cardforge.git
cd exam-cardforge
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e . pytest build twine
pytest
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

## Smoke test

```bash
exam-cardforge sample -o sample.md
exam-cardforge lint sample.md
exam-cardforge build sample.md -o cards.csv
```
