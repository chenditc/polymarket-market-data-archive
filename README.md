# Polymarket public market-data archive

Lossless files from a frozen inventory of **15,421 public market-data files,
329,501,231,170 original bytes**, covering portions of June 13–October 7, 2026 UTC.

**Archive migration is in progress.** Download available shards from the
[snapshot release](https://github.com/chenditc/polymarket-market-data-archive/releases/tag/snapshot-2026-10-07).
Complete coverage is established only when the final `manifest.json` and
`SHA256SUMS` are published. Each available shard also contains its own manifest.

## Contents

- `normalized/bba_1s`: per-token one-second best-bid/ask snapshots.
- `normalized/book_state`: order-book summaries.
- `normalized/price_changes`: aggregate price-level updates.
- `normalized/trades`: observed public trade events.
- `raw/ws`, `raw/rest_books`: public websocket and REST book observations.
- `metadata/markets`, `metadata/tokens`, `universe`: metadata and recorded universe.

Coverage is incomplete and the subscribed universe changes over time. Quotes can
be stale; inspect `is_stale` and `book_age_ms`. Infrastructure logs, configuration,
credentials, private trading/account information and research outputs are excluded.
Four historical source lines contain NUL padding; every original byte is retained.
No new license over upstream data or ownership of upstream data is asserted.

## Download and restore

Each `.tar.zst` shard is independent and contains original relative paths plus
`MANIFEST.json` (SHA-256, byte and line counts for each file). Use a separate
directory per shard to keep its manifest. For example:

```sh
gh release download snapshot-2026-10-07 \
  --repo chenditc/polymarket-market-data-archive --pattern '*.tar.zst'
gh release download snapshot-2026-10-07 \
  --repo chenditc/polymarket-market-data-archive --pattern SHA256SUMS
sha256sum -c SHA256SUMS
mkdir shard-0001
tar --zstd -xf part-0001-*.tar.zst -C shard-0001
```

The final `manifest.json` maps every original path to its downloadable shard.
This file archive preserves exact JSONL bytes; it does not provide hosted SQL.
An earlier partial SQL copy remains at
[DoltHub](https://www.dolthub.com/repositories/chenditc/pm-hf-mm-archive).

Each shard is fully decompressed locally and checked against every original file
hash. After upload, GitHub's release-asset SHA-256 and size must match the exact
verified compressed file before corresponding local sources are retired. If the
server does not supply a digest, full download and reconstruction is required.
