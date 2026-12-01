# Capacity plan: RTI Mate

Full corpus target: + 1,000+ CIC decisions (8,000+ pages)

<!-- generated:start -->
## Measured on my start corpus (2026-11-30 04:35 UTC)

| What | Value |
|---|---|
| Files | 20 |
| Size on disk | 12.1 MB |
| Pages (PDF pages + 1 per 3,000 characters of text/HTML) | 373 |
| Characters of text | 586,584 |
| Estimated tokens (characters / 4) | 146,646 |
| Tokens per page | 393 |
| PDFs with almost no text (scanned? OCR is Day 7) | 1 |
| Files not measured (zip, xlsx, unreadable) | 0 |

## Estimate for the full corpus (target: 3,000 pages)

| What | How | Value |
|---|---|---|
| Scale factor | target / measured | x 8.0 |
| Tokens | measured tokens x scale | 1.18 M |
| Raw files | measured MB x scale | 97 MB |
| Chunks | tokens / 400 x 1.15 overlap | 3,391 |
| Embedding cost, one time | tokens x 1.15 x $0.15 per 1M | $0.20 = Rs 19 |
| Vector storage | chunks x 768 numbers x 4 bytes | 10 MB |
| Text in Postgres | characters x scale x 1.2 | 6 MB |

Assumptions: 4 characters per token, 400-token chunks, 768-dimension embeddings at $0.15 per 1M tokens, Rs 95 per US dollar.
<!-- generated:end -->

## What I conclude

1. Embedding the 8,000-page target is estimated at about **Rs 57 one time**, so cost is not a
   material blocker at this scale; the estimate depends on the token and price assumptions above.
2. The estimate is about **31 MB of vectors + 17 MB of text**, or roughly 48 MB before indexes and
   row overhead. Check the actual database plan quota before loading; that quota was not available
   when this report was written.
3. I am least certain about tokens per page: 433 is estimated from characters divided by four, and
   PDF extraction samples only five pages. Measure representative files with the actual tokenizer.
4. At 10x scale (about 80,000 pages), estimates become **34.6 M tokens, 99,600 chunks, Rs 570
   embedding cost, 310 MB vectors, 170 MB text and 2.3 GB raw files**. Re-measure representative
   files and confirm database/storage limits before scaling.

## Vectors (Day 12)

<!-- vectors:start -->
Measured today: 978 chunks from 299 pages = 3.3 chunks per page, 141,236 tokens.

| | Today | Full target (8,000 pages) |
|---|---|---|
| Chunks | 978 | 26,167 |
| Vectors at 768 numbers | 3.0 MB | 80.4 MB |
| The same at 3072 numbers | 12.0 MB | 321.5 MB |
| The same at 256 numbers | 1.0 MB | 26.8 MB |
| Embedding everything once, list price | Rs 2.01 | Rs 53.85 |

Rule: memory = chunks x numbers per vector x 4 bytes. Allow the same again for the index.
For 1,000,000 chunks at 768 numbers: 3.1 GB of vectors.
<!-- vectors:end -->
