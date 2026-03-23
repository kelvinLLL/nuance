# Novel Nuance

Daily discovery pipeline plus a Docusaurus site for tracking interesting, high-value items across AI, programming, and psychology.

## Run the pipeline with fixtures

```bash
uv run novel-nuance --workspace . --date 2026-03-23 --fixtures tests/fixtures/sample-observations.json
```

## Run the pipeline with live sources

```bash
uv run novel-nuance --workspace . --date 2026-03-23
```

Optional:

- Set `GITHUB_TOKEN` to raise GitHub API limits.

## Prepare the Python environment

```bash
uv lock
uv sync
```

## Run tests

```bash
uv run python -m unittest discover -s tests -p 'test_*.py' -v
```

## Start the docs site

```bash
cd site
npm install
npm run start
```
