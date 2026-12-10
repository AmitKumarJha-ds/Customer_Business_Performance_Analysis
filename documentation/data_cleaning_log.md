# Cleaning decisions and verification

| Fields | Treatment and rationale |
|---|---|
| Order, item and review timestamps | Parse declared second-resolution timestamps; leave blanks unchanged. Timestamps are timezone-naive as supplied. Do not derive missing delivery dates. |
| Item price, freight and payment value | Use exact decimals with two places. Reject excess precision rather than rounding. Keep these three measures separate. |
| Integer analysis fields | Convert to nullable integers, including physical product measurements; do not estimate unknown measurements. |
| IDs and ZIP prefixes | Preserve as text to retain leading zeroes. Preserve review composite identity and original product column spellings. |
| Review title and message | Keep missing text blank. A display label such as “No comment provided” would turn missing data into text and could inflate comment counts. |
| Product category | Preserve the source value, including blanks. In downstream reporting, distinguish a missing category (Unknown) from a populated category without an English mapping (Untranslated). |

No records were deleted or imputed. All eight emitted CSVs were reloaded using the declared types and compared to the typed frames, including row order and values. The pipeline checks per-column blank counts, the positions of missing values, expected counts and keys, relationship coverage, and input SHA-256 hashes. A snapshot is published only after verification and an existing destination is refused. These are verified CSVs, not a tested MySQL import package.
