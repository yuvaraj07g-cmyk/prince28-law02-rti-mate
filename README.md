# RTI Mate
**Live:** https://rti-mate.onrender.com
[![CI](https://github.com/yuvaraj07g-cmyk/prince28-law02-rti-mate/actions/workflows/ci.yml/badge.svg)](https://github.com/yuvaraj07g-cmyk/prince28-law02-rti-mate/actions/workflows/ci.yml)
[![Live health](https://img.shields.io/website?url=https%3A%2F%2Frti-mate.onrender.com%2Fhealth)](https://rti-mate.onrender.com/health)

Helps citizens write effective RTI applications and appeals, with the right authority, fees, time limits and Information Commission decisions cited.

**Deployment status:** The live service passed `/health`, `/ready`, and `/v1/documents?limit=1` smoke checks on 2026-11-25. It reports version `30e297c5f5a042acb5bf997fa3600cf0e7b84a2a`; the latest `main` commit has not deployed because its CD migration run failed. See [CD runs](https://github.com/yuvaraj07g-cmyk/prince28-law02-rti-mate/actions/workflows/cd.yml).

- [API docs](https://rti-mate.onrender.com/docs)
- [Health](https://rti-mate.onrender.com/health)

## Who it's for

Resident welfare association secretary in Tambaram who wants road-repair spending details from the municipality.

## The problem

People ask vague RTI questions, go to the wrong public authority or get rejected under exemptions, and don't know how commissions decided similar cases.

## Data sources

RTI Act 2005, RTI Rules 2012, Tamil Nadu RTI rules, DoPT RTI guides and FAQs, 1,000+ Central Information Commission decisions.

- https://cic.gov.in/
- https://rtionline.gov.in/
- https://rti.gov.in/
- Terms: Public law and decisions. Cite section or decision number.

## Collecting documents

### Door 3: add pages from a sitemap

Check the site's `robots.txt` and reuse terms first. A sitemap command only adds
matching page URLs to `data/sources.csv`; it does not download them.

```powershell
uv run python scripts/fetch.py sitemap https://SITE/sitemap.xml --include /docs/ --limit 300 --source NAME --licence "LICENCE OR TERMS"
uv run python scripts/fetch.py urls
```

`--include` and `--exclude` can each be repeated. Review `data/sources.csv` and
remove any rows you do not want before running `urls`.

### Door 4: register files downloaded by hand

Use this when the site blocks automated access or documents require a search
form. If the terms allow personal downloads, save the files under
`data/raw/NAME/`, then register them:

```powershell
uv run python scripts/fetch.py manual data/raw/NAME --from-url https://SITE/page-with-the-links --source NAME --licence "LICENCE OR TERMS"
```

This records provenance and file hashes in `data/manifest.jsonl`. Run it again
after adding files; already registered files are skipped.

## Hardest problem (my interview story)

Exemptions and jurisdiction: Section 8 exemptions decide many cases; answers must cite decisions correctly and tell central from state public authorities (a municipality goes to the State Information Commission).

## Signature feature

RTI builder: type what you want to know and get precise questions that avoid common exemptions, with the right authority.

## Target metric

Correct authority and time limits for 95%+ of 30 scenarios.

## Run it locally

```bash
uv sync
cp .env.example .env   # Windows: copy .env.example .env
uv run uvicorn rti_mate.api.main:create_app --factory --reload
```

Then open http://localhost:8000/docs

### Ask a question

`POST /v1/ask` accepts a JSON body such as `{"question":"What is the RTI response time?"}`.
It returns the answer, request latency in seconds, and a `cached` flag. Successful answers
are kept in a bounded in-memory cache for the lifetime of that API process. The endpoint
uses the configured chat prompt and LLM providers; configure their API keys in `.env`.

## Checks

```bash
uv run poe test
uv run poe lint
```

PostgreSQL integration tests use a dedicated test database. Start the Compose database
with `docker compose up -d db`, then run `uv run poe test-integration`. The integration
fixture creates a fresh database, applies migrations, and drops it after the run.
Without `TEST_DATABASE_URL`, the eight integration tests are skipped.

## Run locally in one command

You need Docker Desktop running. From a fresh clone:

```bash
docker compose up --build
```

This starts Postgres (with pgvector), Redis, runs the migrations and loads the sample data once, then starts the API.

- API docs: http://localhost:8000/docs
- Liveness: http://localhost:8000/health
- Readiness (checks the database): http://localhost:8000/ready

If port 8000 is already in use, set `$env:API_PORT = "8001"` in PowerShell before starting Compose, then use port 8001 for these URLs.

Stop with `Ctrl+C`, then `docker compose down`. Add `-v` to also delete the database volume.

## Develop and test

| Task | Mac / Linux | Windows |
|---|---|---|
| Run the API with reload | `make dev` | `uv run poe dev` |
| Unit tests (no network) | `make test` | `uv run poe test` |
| Integration tests (needs `docker compose up`) | `make test-integration` | `uv run poe test-integration` |
| Coverage report | `make cov` | `uv run poe cov` |
| Lint and format check | `make lint` | `uv run poe lint` |
