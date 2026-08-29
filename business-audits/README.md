# Business Audits — Tree Service GBP Portfolio

Downloadable intelligence package produced from the Apify Google Maps scrape (`raw/apify.json`).

## Quick start

1. Read **[SUMMARY.md](SUMMARY.md)** for portfolio conclusions, maturity model, pricing, and AWS unit economics.
2. Browse **[INDEX.md](INDEX.md)** to filter by stage / builder / spend.
3. Open any file under **`listings/`** for a per-business dossier.

## Reproduce

```bash
python3 scripts/audit_websites.py      # tech + maturity markdowns
python3 scripts/enrich_external.py     # optional SERP enrichment (rate-limited)
```

## Zip

`tree-service-business-audits.zip` at repo root (when built) contains this folder.
