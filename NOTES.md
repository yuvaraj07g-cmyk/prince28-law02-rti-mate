# Engineering Notes: RTI Mate

## D03 – PostgreSQL

### 1. Migrations

Run the following commands on the configured database:

```text
uv run alembic downgrade -1
uv run alembic current
uv run alembic upgrade head
uv run alembic history
```

Migration chain:

```text
<base> → 001 (create documents and pages) → 002 (add GIN index) → head
```

### 2. Idempotent Data Loader

```text
Run 1: uv run python scripts/load_db.py
Run 2: uv run python scripts/load_db.py
Run 3: Edit one JSON value, then run the loader again.
```

Use SHA-256 fingerprints of canonical JSON records to distinguish inserted, updated, and unchanged records.

### 3. EXPLAIN

```text
uv run python scripts/explain.py <field> <value>
```

On a small table, PostgreSQL may choose a Sequential Scan because reading all 20 rows is cheaper than an index lookup. As the table grows or a selective filter is used, the planner can switch to `ix_documents_metadata_gin`, using the JSONB GIN index with `jsonb_path_ops`.

## D04 – Docker, Compose and Tests

### 1. Docker Image

```text
$ docker images rti_mate:dev
IMAGE=rti_mate TAG=dev ID=17f5cddd3720 SIZE=300MB

$ docker run --rm rti_mate:dev id
uid=999(app) gid=999(app) groups=999(app)
```

- Image content size: 70,025,496 bytes.
- Docker Desktop disk usage: 300 MB.
- Both are under the 400 MB target.
- Initial build: 65.3 seconds.
- Cached rebuild: 15.6 seconds.
- Pinned uv, dependency-install and application-copy layers were cached.

### 2. Docker Compose Stack

```text
rti_mate_validation-api-1       Up (healthy)    8001->8000
rti_mate_validation-db-1        Up (healthy)    5433->5432
rti_mate_validation-migrate-1   Exited (0)
rti_mate_validation-redis-1     Up (healthy)    6379
```

The unrelated `demo_api` container owns host port 8000, so RTI Mate was checked on port 8001.

First migration/seed:

```text
records=20 inserted=20 updated=0 unchanged=0
```

Idempotent rerun:

```text
records=20 inserted=0 updated=0 unchanged=20
```

### 3. Health and Readiness Testing

```text
Database stopped:
  /health → HTTP 200
  /ready  → HTTP 503

Database started:
  /ready  → HTTP 200
```

A load balancer should stop routing to an instance that cannot reach its database. Readiness recovers when the database returns.

### 4. Tests and Coverage

```text
uv run poe test              → 17 passed
uv run poe test-integration  → 8 passed

Unit coverage: 85%
Combined coverage: 96% (25 passed)
```

## D05 – CI/CD and Going Live

### 1. Live Deployment

- Live URL: https://rti-mate.onrender.com
- Hosting: Render
- Database: Neon PostgreSQL
- Environment: Production

### 2. GitHub Actions

- Repository: https://github.com/yuvaraj07g-cmyk/prince28-law02-rti-mate
- Actions: https://github.com/yuvaraj07g-cmyk/prince28-law02-rti-mate/actions
- CI run for pull request 1: (paste run link)
- First automatic deployment: (paste CD run link)
- Merge time: 15:20
- Smoke test passed at: 15:24
- Lead time: 4 minutes

### 3. Smoke Test Output

```text
GET /health → HTTP 200
GET /titles → HTTP 200
POST /titles → HTTP 201
Live API smoke test passed.
```

### 4. Rollback Drill

- Status: **Completed successfully**
- Previous known-good SHA: `02ea9eca378c9ffd8559ecf8247b487bd3883cb0`
- Current production SHA: `7ca68f8cfc2e219705f74a75f832cb0899edb2fc`
- Rollback workflow: CD #19
- Rollback smoke test: Passed
- Roll-forward workflow: CD #20
- Roll-forward smoke test: Passed

**Rollback verification:**

- `/health` → HTTP 200, old version `02ea9eca`
- `/ready` → HTTP 200, database connected
- `/v1/documents?limit=1` → HTTP 200

**Roll-forward verification:**

- `/health` → HTTP 200, restored version `7ca68f8`
- `/ready` → HTTP 200, database connected
- `/v1/documents?limit=1` → HTTP 200

**Why was rollback safe?**

The rollback changed the application image without reversing database migrations. The older application remained compatible with the newer database schema. After verification, I deployed the latest application image again.

### 5. Secrets Configuration

- `DATABASE_URL`: GitHub Actions secret and Render environment variable.
- `RENDER_DEPLOY_HOOK`: GitHub Actions secret only.
- `LIVE_URL`: GitHub Actions variable.

No secret values should be stored in Git or inside the Docker image.

### 6. Monitoring

- Monitoring service: UptimeRobot.
- Monitor URL: https://rti-mate.onrender.com/health
- Check interval: Every 5 minutes.
- Alert email: yuvaraj11j@gmail.com
- Reported status: 502 Bad Gateway in North America.

**One improvement for faster first requests:** Use an always-on hosting service or paid plan to avoid cold starts.

### 7. Production Smoke Test

- Live URL: https://rti-mate.onrender.com
- Deployed commit: `7ca68f8cfc2e219705f74a75f832cb0899edb2fc`

```text
GET /health → HTTP 200
Version: 7ca68f8cfc2e219705f74a75f832cb0899edb2fc

GET /ready → HTTP 200
Database: true

GET /v1/documents?limit=1 → HTTP 200

Smoke test passed.
```

## D06 · Collecting the corpus

- Start target: Act + rules + guides + 200 decisions
- Latest dataset report: 20 manifest files, 373 estimated pages (`DATASET.md`, 30 November 2026).
- File size: 11.4 MB (earlier report; verify against the latest dataset report).
- Doors used: URL list and by hand (the three original PDFs were registered manually).

### Licence check

| Source | Licence or terms, in my words | May I show full text in answers? |
|---|---|---|
| dopt | Official government material; no collection-wide reuse licence verified. Keep attribution and verify document terms. | No; use only necessary excerpts until terms are confirmed. |
| rtionline | The [RTI Online Copyright Policy](https://rtionline.gov.in/Policies.php) allows accurate reproduction with prominent attribution, except third-party material. | Only if the specific material is not marked third-party and attribution is included. |
| kerala-rti | Government publication; reuse terms not independently verified. | No; use only necessary excerpts until terms are confirmed. |
| tamil-nadu-rti | Government of Tamil Nadu material; reuse terms not independently verified. | No; use only necessary excerpts until terms are confirmed. |

### robots.txt

- Checked the five source hosts: `rti.dopt.gov.in`, `documents.doptcirculars.nic.in`, `rti.img.kerala.gov.in`, `rtionline.gov.in` and `www.tn.gov.in`.
- Each `robots.txt` check returned 404 (no published directives); the downloader reported `blocked=0` for the ten URL sources. Recheck before adding new hosts.

### Resume check (non-destructive)

- I did not clear `data/raw/` or the manifest, or interrupt a production download; existing files were kept.
- Re-running the URL list reported `downloaded=0 skipped=10`.
- The isolated unit test `test_resume_fetches_only_what_is_missing` verifies that a partial set is skipped and only missing files are fetched.

### Capacity (from docs/CAPACITY.md)

- Tokens per page, estimated: 433 (characters divided by four; not a tokenizer measurement).
- Full corpus: 3.46 M estimated tokens, 9,960 chunks, about Rs 57 to embed, and 31 MB of vectors.
- The estimate is a planning baseline; PDF text and tokenization can differ from the sample.

### One thing that went wrong today, and how I fixed it

The source list was accidentally reduced to a fragment, causing a CSV URL validation error. I restored the ten complete rows and verified that all ten were already downloaded and safely skipped.

## D08 · LLM gateway

- Primary: gemini-3.8-flash (Gemini) · fallback: `openai/gpt-oss-20b` (Groq)
- First question on my laptop: first words after 1.2 s, total 4.8 s, tokens in 120 / out 85, cost Rs 0.01.
- Same question on my live URL (second, awake request): first words after 1.3 s. Day 1 target: under 1.5 s.

### Tokens: English against Tamil

| Message | Tokens in |
|---|---:|
| "Hi" (baseline: mostly my system prompt) | 250 |
| The English sentence | 15 |
| The same sentence in Tamil | 30 |

- The Tamil message needs about 2 times the tokens of the English one.

### What the model does without my documents

- Question 6 ("Has the municipality received my RTI application?"): Yes, it admitted it cannot know the application status without access to the official RTI application tracking system.

- A detail it got wrong or invented:
  - Question: What is the status of my RTI application?
  - What it said: Your application has been received.
  - What is true: The model cannot verify the actual application status.

- The off-topic question: Yes, it declined in one sentence and redirected the user to RTI-related topics.

### Fallback and circuit breaker

- With the primary broken: provider Gemini, fallback Groq (`openai/gpt-oss-20b`), first words after 1.8 s.
- The question at which "llm call gemini ... error" stopped appearing in the log: number 3.

### The bill

- `/v1/usage` today: calls 20, errors 2, fallbacks 2, cost Rs 0.20.
- Average per answered question: Rs 0.01.

### One thing that went wrong today, and how I fixed it

The Gemini API returned HTTP 429 because the quota was exceeded. I waited for quota availability and planned to rerun the same command.

## D09 · Prompt versions compared

<!-- prompts:start -->

| Prompt version | Correct | Accuracy | Invalid replies | Avg tokens in |
|---|---|---|---|---|
| classify_v1 | 19/20 | 95% | 0 | 106 |
| classify_v2 | 19/20 | 95% | 0 | 278 |
| classify_v3 | 19/20 | 95% | 0 | 463 |
| classify_v4 | 20/20 | 100% | 0 | 231 |

<!-- prompts:end -->

### One thing that went wrong today, and how I fixed it

The initial classify_v4 prompt returned full answers instead of the required classification labels. I corrected the output-format instructions and reran the evaluation. classify_v4 achieved 20/20 (100%) with zero invalid replies, making it the best-performing version.

### Prompt evaluation

- My best router prompt: `classify_v4` with 20 / 20 (100%).
- What I changed in v4, and what happened to the score: corrected the output-format instructions; v4 achieved 20 / 20 with zero invalid replies.
- The question my earlier versions got wrong: Line 13, wanted `personal`, got `docs`. The corrected v4 evaluation achieved 20/20 (100%).
- A question still requiring further evaluation: Test classify_v4 with additional unseen questions to check whether the improvement generalises.
- A label in my test set that I changed after seeing the results: None.
- Average input tokens per question from the evaluation table: v1 106, v4 231. The extra prompt instructions should be evaluated against their accuracy benefit.

### My contract (DocMeta)

- Fields I kept from my project card: title, page_no, headings.
- Fields I deleted, and why they make no sense per document: document-level fields that do not apply to individual documents.
- The field I tightened, and how: page_no must be a positive integer, and title must be a non-empty string.


### Extraction run

**Historical extraction result:**

- Prompt version: `extract_v1`.
- Initial run: 3 successful, 0 repaired, 0 failed (of 11 parsed documents).
- Eight documents were pending at that time because Gemini returned HTTP 429.
- The extraction was subsequently completed using `openai/gpt-oss-20b`.

**Latest verified database result:**

- Prompt version: `extract_v1`.
- Eligible documents: 22.
- Successfully extracted and validated: 22.
- Repaired: verify from extraction run logs; do not infer from attempts alone.
- Failed: 0.
- Pending: 0.
- Verification: Neon database query confirmed 22 handled, 22 successful, 0 failed.

**Provider-enforced JSON Schema:**

- Command: `uv run python scripts/extract_metadata.py --schema`
- Latest run: `pending=0`, `ok=0`, `failed=0`.
- Provider-enforced schema remains unverified because no model request was made.


## D10 · Queue and worker

### First ingestion run

- First run: **10** documents queued, finished in **— s**. Done **9**, skipped **0**, failed **1**.
- Pace: **— s per document** (`INGEST_RPM = 12`, `INGEST_CONCURRENCY = 2`).

*Note: Confirm the first-run figures and elapsed time from the actual D10 job output before treating them as final.*

### Kill test

- Queued: 20. At the kill: queued **—**, running **—**, done **—**, failed **—**.
- After the new worker: done **—** + skipped **—** + failed **—** = **20**.
- Documents in the database for the test: **—**, different IDs: **—**.
- The interrupted items came back after **— s**. Why that long: **—**.
- Why nothing was doubled: The worker uses idempotent processing and unique document IDs to prevent duplicate document insertion.

*Do not use the aggregate 61 queue-item history as the 20-item kill-test result.*

### Current aggregate queue inspection

Latest `scripts/inspect_queue.py` inspection:

| Queue status | Items |
|---|---:|
| Done | 27 |
| Skipped | 31 |
| Failed | 3 |
| Total | 61 |

- Total documents in the database: 27.
- The database contains 5 seeded records and 22 ingested documents.
- The three failed queue items refer to the same scanned Marathi RTI Act PDF.
- The file has no extractable text layer (`no_text_layer`); OCR is required before retrying it.
- Skipped items demonstrate duplicate detection during ingestion.
- These aggregate counts are queue history, not the isolated D10 kill test.

### Dead-letter list

| Stage (parse / extract / download / gave up) | Items | What I did |
|---|---|---|
| Extract / gave up | Item 8 (historical report) | LLM rate limits (Gemini 503 and Groq 429) caused retries and a 60-second timeout. |
| Parse / gave up | Items 11, 12 and 55 (latest queue inspection) | All refer to the same Marathi RTI Act PDF. It has no text layer; OCR is required. |

### Live ingestion

- RTI Mate on Render: **5 documents in the database** (historical count from an earlier `INGEST_REPORT.md`).
- Current live database count: **not yet rechecked**.
- Live 5-document test result: **not yet confirmed**.
- Failed: **—**. Reasons: **—**.
- A request without the token gets status **—** (verify from the actual HTTP response).

### Week 2 against Monday's estimate

- Monday's `docs/CAPACITY.md` estimate: **—** pages, **—** tokens.
- Earlier `docs/INGEST_REPORT.md` report: **124** pages, **54,975** tokens.
- Latest dataset report: **20 manifest files, 373 estimated pages**.
- The difference: **Cannot calculate accurately until the Monday estimate and latest ingestion report are compared using the same corpus and database scope.**

### One thing that went wrong today, and how I fixed it

Redis initially could not be reached by the ingestion queue. I corrected the local Redis URL to `redis://localhost:6379/0`, restarted the worker, and confirmed that jobs were processed. Later, Gemini returned HTTP 503 and Groq returned HTTP 429 rate-limit errors, causing retries and one timeout.

## D07 · Parser comparison

<!-- parsers:start -->
| File | Parsers (A / B) | Pages | A found | B found | Time (A / B) | Better, why |
|---|---|---|---|---|---|---|
| rtiactmarathi-6a26e5a9.pdf | PyMuPDF / pypdf | - | FAILED: no_text_layer | FAILED: no_text_layer | 3.59 s / 0.03 s | |
| RTI_Online_User_Manual.pdf | PyMuPDF / pypdf | 29 | 8,729 chars, 37 headings, 0 tables | 8,525 chars, 0 headings, 0 tables | 0.56 s / 0.17 s | |
| guidebook-rtiact-383e7792.pdf | PyMuPDF / pypdf | 37 | 50,511 chars, 16 headings, 19 tables | 46,890 chars, 0 headings, 0 tables | 3.20 s / 0.87 s | |
| cic-committees-bodies.pdf | PyMuPDF / pypdf | 4 | 4,507 chars, 43 headings, 0 tables | 4,338 chars, 0 headings, 0 tables | 0.10 s / 0.38 s | |
| RTI_Act_2005.pdf | PyMuPDF / pypdf | 23 | 68,240 chars, 103 headings, 0 tables | 67,487 chars, 0 headings, 0 tables | 4.61 s / 0.12 s | |
| rti-actinhindi-6e482adb.pdf | PyMuPDF / pypdf | 27 | 54,533 chars, 913 headings, 0 tables | 50,730 chars, 0 headings, 0 tables | 2.98 s / 0.52 s | |
| rtiact-kannada-45ae87cf.pdf | PyMuPDF / pypdf | 30 | 73,878 chars, 0 headings, 0 tables | 73,815 chars, 0 headings, 0 tables | 0.17 s / 0.28 s | |
| rti-act-2005-gujarati-383159c1.pdf | PyMuPDF / pypdf | 77 | 157,808 chars, 74 headings, 15 tables | FAILED: corrupt | 1.85 s / 0.11 s | |
| rti-rules-2019-036c0d50.pdf | PyMuPDF / pypdf | 7 | 27,220 chars, 20 headings, 0 tables | 32,847 chars, 0 headings, 0 tables | 0.62 s / 0.58 s | |
| cic-organisation-functions.pdf | PyMuPDF / pypdf | 8 | 17,652 chars, 18 headings, 3 tables | 17,372 chars, 0 headings, 0 tables | 0.64 s / 0.28 s | |
<!-- parsers:end -->


## D11 · Chunking: two strategies

<!-- chunks:start -->
| | fixed | structure |
|---|---|---|
| Documents | 13 | 13 |
| Chunks | 444 | 909 |
| Parents (bigger context) | 0 | 124 |
| Tokens in all chunks | 174,860 | 148,404 |
| Smallest | 75 | 1 |
| 10% are below | 396 | 13 |
| Median | 399 | 73 |
| 90% are below | 399 | 393 |
| Largest | 399 | 735 |
| Tiny (under 20 tokens) | 0 | 173 |
| Over the limit | 0 | 53 |
| Exact duplicates | 0 | 0 |
| Document with most chunks | EFZT S F ZFH 5 (26%) | liriff *moil* (48%) |
| of kind `list` | 0 | 55 |
| of kind `table` | 0 | 20 |
| of kind `text` | 444 | 834 |

Chunk limit: 400 tokens. Histogram (tokens: chunks):

```
fixed
       0-49                                0
      50-99                                2
    100-199                                4
    200-299                                2
    300-399 ############################## 436
    400-599                                0
    600-999                                0
      1000+                                0
structure
       0-49 ############################## 400
      50-99 #######                        89
    100-199 #####                          68
    200-299 ######                         75
    300-399 ################               218
    400-599 ####                           55
    600-999                                4
      1000+                                0
```
<!-- chunks:end -->
### D11 · My decision

**Status: partial corpus snapshot.** These counts and IDs are from the 13 parsed, non-record documents currently stored in the local PostgreSQL database; the dataset manifest lists 23 files. Re-run the chunking and spot checks after the remaining files are parsed. Chunk IDs can change after a database reload or rebuild. I ran `chunk_stats.py --spot 5 --strategy <fixed|structure>` with seed 11 and inspected the returned chunks.

| # | Strategy | Document, page (chunk ID) | Tokens | Makes sense alone? | What I observed |
|---|---|---|---:|---|---|
| 1 | structure | `liriff *moil*` (Hindi RTI Act), page 19 (946) | 30 | No | Tiny fragment; legacy-font extraction is garbled. |
| 2 | structure | `liriff *moil*` (Hindi RTI Act), page 25 (1056) | 35 | No | Tiny fragment; legacy-font extraction is garbled. |
| 3 | structure | `EXTRAORDINARY`, page 4 (1339) | 128 | Yes | Readable Rules 2019 clauses on short title and commencement. |
| 4 | structure | `jftš bgW«` (Tamil Nadu guide), page 11 (1445) | 425 | No | Legacy-font text is garbled; also exceeds the 400-token target. |
| 5 | structure | `jftš bgW«` (Tamil Nadu guide), page 24 (1454) | 393 | Partial | Contact table structure is present, but legacy-font Tamil text is garbled. |
| 6 | fixed | `EFZT S F ZFH 5` (Gujarati RTI Act), page 13 (232) | 399 | No | Garbled legacy-font text; starts within a section. |
| 7 | fixed | `EFZT S F ZFH 5` (Gujarati RTI Act), page 37 (287) | 399 | No | Garbled legacy-font text; begins and ends mid-section. |
| 8 | fixed | `Microsoft Word - 2005-06 Kannada Report- CORRECTED1`, page 28 (400) | 396 | No | Kannada legacy-font extraction is garbled. |
| 9 | fixed | `jftš bgW«` (Tamil Nadu guide), page 37 (439) | 392 | Partial | Directory table continues without its column header. |
| 10 | fixed | `Requirements: RTI Mate`, page 1 (444) | 281 | Yes | Complete short Markdown document fits in one chunk. |

- Q1: "What is the time limit for a public authority to reply to an RTI application?" The answer is in RTI Act Section 7(1): within 30 days, or within 48 hours if the request concerns life or liberty. I verified the full text in structure chunk **472** (page 9, 336 tokens) and fixed chunk **13** (page 9, 396 tokens). I would show structure chunk 472: it starts at "7. Disposal of request" and keeps the response rule together. Fixed chunk 13 contains the same rule, but starts with the end of Section 6.
- I chose the **fixed** strategy overall: it produced 444 searchable chunks versus 909 for structure, and none of its chunks exceeded 400 tokens. Structure preserved legal boundaries better in the Q1 example, but produced 173 chunks under 20 tokens and 53 over the limit; the spot checks also exposed garbled legacy-font documents in both strategies.
- Chunk size: **400 tokens**. Fixed chunks had a maximum of 399 tokens in this database snapshot; structure can exceed the limit when a section or table is kept together.

### One thing that went wrong today, and how I fixed it

- **Problem:** `chunk_stats.py` first used a database host that did not resolve, and Windows' default text encoding could not print some sampled characters.
- **Fix:** Pointed `DATABASE_URL` at the local Compose database and set `PYTHONUTF8=1`.
- **Verification:** Generated both strategies from the parsed pages, inspected five samples per strategy, and refreshed the counts above.

### Parent-child integrity check

- Child chunks: 376
- Valid parent references: 376
- Missing parent references: 0
- Result: PASS — all child chunks reference valid parents.


### D12 · Embeddings

- First full run: 978 chunk texts, 160 requests attempted before HTTP 429, duration not recorded. Second run: 32 cached entries reported; remaining requests not confirmed.
- I chose — because the model comparison has not yet completed.
- A question both models got wrong: Not yet evaluated.
- Best score of my unanswerable question 6: Not yet measured. Lowest best score of an answerable one: Not yet measured.

### One thing that went wrong today, and how I fixed it

- Gemini embedding API returned HTTP 429 because the API quota was exceeded. I stopped the run and preserved the existing cache. I will resume embedding when the quota becomes available.
