# Ingestion report

<!-- generated:start -->
_Generated 30 Nov 2026 10:03 from the database._

| What | Count |
|---|---|
| Documents in the database | 13 |
| Pages | 321 |
| Tokens of text (characters ÷ 4) | 149,599 |
| Files the parser gave up on | 1 |
| Documents with an extracted record | 13 |
| Documents whose extraction failed | 0 |

| Queue | Count |
|---|---|
| Ingest jobs started | 4 |
| Items finished (done or skipped) | 18 |
| Items that needed more than one try | 6 |
| Items in the dead-letter list | 2 |

Model calls for extraction: 70 · tokens in 77,406 · tokens out 28,873 · cost at list price Rs 1.37

Last job `b8c36d188afc4cf78a59ca38583bb3e9`: 8 requested, 8 ok, 0 failed, 4.0 minutes.

Dead-letter list by stage: parse 2
<!-- generated:end -->

## What I learnt

(three lines, yours)
1. I implemented a reliable document-ingestion pipeline using Redis queues and background workers.
2. I added retry handling and dead-letter tracking to identify documents that repeatedly fail during parsing.
3. I successfully extracted metadata from all 13 database documents; the scanned Marathi RTI Act PDF requires OCR because it has no extractable text layer.
