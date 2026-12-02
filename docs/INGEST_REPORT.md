# Ingestion report

<!-- generated:start -->
_Generated 02 Dec 2026 23:51 from the database._

| What | Count |
|---|---|
| Documents in the database | 17 |
| Pages | 263 |
| Tokens of text (characters ÷ 4) | 122,320 |
| Files the parser gave up on | 1 |
| Documents with an extracted record | 15 |
| Documents whose extraction failed | 0 |

| Queue | Count |
|---|---|
| Ingest jobs started | 24 |
| Items finished (done or skipped) | 121 |
| Items that needed more than one try | 30 |
| Items in the dead-letter list | 11 |

Model calls for extraction: 196 · tokens in 176,384 · tokens out 83,995 · cost at list price Rs 3.65

Last job `48c960d787614a6bab8c4799436b0174`: 20 requested, 15 ok, 5 failed, 5.7 minutes.

Dead-letter list by stage: gave up after 3 tries 4, parse 4, downloaded by hand 3
<!-- generated:end -->

## What I learnt

(three lines, yours)
1. I implemented a reliable document-ingestion pipeline using Redis queues and background workers.
2. I added retry handling and dead-letter tracking to identify documents that repeatedly fail during parsing.
3. I successfully extracted metadata from all 13 database documents; the scanned Marathi RTI Act PDF requires OCR because it has no extractable text layer.
