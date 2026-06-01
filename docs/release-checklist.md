# Release Checklist

1. Run tests.

```bash
pytest
```

2. Run the example lint check.

```bash
exam-cardforge lint examples/408.md
```

3. Build the example CSV.

```bash
exam-cardforge build examples/408.md -o dist/408-anki.csv
```

4. Update `CHANGELOG.md`.
5. Create a Git tag.
6. Publish a GitHub release.

