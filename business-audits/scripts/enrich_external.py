#!/usr/bin/env python3
"""Opportunistic external enrichment via Google SERP snippets + NM SOS portal probe.

Angi/HomeAdvisor and OpenCorporates frequently block bots; we capture research URLs
already in each listing and attempt Google snippet mining for filing-year hints.
"""

from __future__ import annotations

import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
ROWS = ROOT / "raw" / "audit_results.json"
OUT = ROOT / "raw" / "external_enrichment.json"
LISTINGS = ROOT / "listings"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"


def google_snippets(query: str) -> dict:
    url = "https://www.google.com/search?q=" + requests.utils.quote(query) + "&hl=en&num=10"
    try:
        r = requests.get(url, timeout=15, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
        html = r.text
    except Exception as e:
        return {"query": query, "error": str(e), "years": [], "snippets": []}

    # crude snippet extraction
    snippets = re.findall(r"<div[^>]*class=\"?[A-Za-z0-9 ]*BNeawe[^>]*>\s*<div[^>]*>(.*?)</div>", html, re.S)
    if not snippets:
        snippets = re.findall(r"<span[^>]*class=\"?[A-Za-z0-9 ]*aCOpRe[^>]*>(.*?)</span>", html, re.S)
    clean = []
    for s in snippets[:8]:
        t = re.sub(r"<[^>]+>", " ", s)
        t = re.sub(r"\s+", " ", t).strip()
        if len(t) > 40:
            clean.append(t[:400])

    years = sorted(set(int(y) for y in re.findall(r"\b(19[8-9]\d|20[0-2]\d)\b", " ".join(clean)) if 1980 <= int(y) <= 2026))
    # incorporation language
    incorp = []
    for s in clean:
        if re.search(r"incorporat|formed|filed|founded|established|since\s+\d{4}|LLC|entity", s, re.I):
            incorp.append(s)

    angi_mentions = any(re.search(r"\bangi\b|homeadvisor", s, re.I) for s in clean)
    bbb_mentions = any(re.search(r"\bbbb\b|better business", s, re.I) for s in clean)
    yelp_mentions = any(re.search(r"\byelp\b", s, re.I) for s in clean)

    return {
        "query": query,
        "status": r.status_code,
        "years_mentioned": years,
        "likely_start_year_guess": min(years) if years else None,
        "incorporation_like_snippets": incorp[:4],
        "snippets": clean[:5],
        "angi_or_ha_mentioned": angi_mentions,
        "bbb_mentioned": bbb_mentions,
        "yelp_mentioned": yelp_mentions,
    }


def enrich_one(row: dict) -> dict:
    title = row.get("title") or ""
    city = row.get("city") or "New Mexico"
    state = row.get("state") or "New Mexico"
    q1 = f'"{title}" "{state}" LLC OR Inc OR "secretary of state" OR incorporated OR founded'
    q2 = f'"{title}" {city} Angi OR HomeAdvisor OR BBB OR Yelp tree service'
    sos = google_snippets(q1)
    time.sleep(0.4)
    dirs = google_snippets(q2)
    return {
        "placeId": row["placeId"],
        "title": title,
        "sos_search": sos,
        "directory_search": dirs,
        "entity_name_suggests_formal_entity": bool(re.search(r"\b(LLC|L\.L\.C|Inc|Corp)\b", title, re.I)),
    }


def append_to_markdown(row_enrich: dict):
    # find matching listing file
    pid = row_enrich["placeId"]
    rows = json.loads(ROWS.read_text())
    match = next((r for r in rows if r["placeId"] == pid), None)
    if not match:
        return
    fname = match.get("file")
    if not fname:
        return
    path = LISTINGS / fname
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    if "## Live external enrichment" in text:
        return
    sos = row_enrich["sos_search"]
    dirs = row_enrich["directory_search"]
    block = [
        "",
        "## Live external enrichment (best-effort)",
        "",
        f"- **Formal entity name:** {row_enrich['entity_name_suggests_formal_entity']}",
        f"- **Years mentioned in SOS/web snippets:** {sos.get('years_mentioned') or '—'}",
        f"- **Earliest year guess (heuristic, verify via SOS):** {sos.get('likely_start_year_guess') or '—'}",
        f"- **Angi/HomeAdvisor mentioned in SERP:** {dirs.get('angi_or_ha_mentioned')}",
        f"- **BBB mentioned in SERP:** {dirs.get('bbb_mentioned')}",
        f"- **Yelp mentioned in SERP:** {dirs.get('yelp_mentioned')}",
        "",
    ]
    if sos.get("incorporation_like_snippets"):
        block.append("### Filing / longevity snippets")
        block.append("")
        for s in sos["incorporation_like_snippets"]:
            block.append(f"> {s}")
            block.append("")
    if dirs.get("snippets"):
        block.append("### Directory / reputation snippets")
        block.append("")
        for s in dirs["snippets"][:3]:
            block.append(f"> {s}")
            block.append("")
    block.append("_Automated SERP mining is noisy — confirm Secretary of State filing dates before underwriting offers._")
    block.append("")
    path.write_text(text.rstrip() + "\n" + "\n".join(block), encoding="utf-8")


def main():
    rows = json.loads(ROWS.read_text())
    # Prioritize: formal entities, then high review, then with website
    scored = sorted(
        rows,
        key=lambda r: (
            0 if re.search(r"\b(LLC|Inc|Corp)\b", r.get("title") or "", re.I) else 1,
            -(r.get("reviewsCount") or 0),
            0 if r.get("website") else 1,
        ),
    )
    # Enrich top 60 to balance coverage vs rate limits
    targets = scored[:60]
    print(f"Enriching {len(targets)} businesses via Google SERP...")
    results = []
    for i, row in enumerate(targets, 1):
        try:
            er = enrich_one(row)
            results.append(er)
            append_to_markdown(er)
            print(f"  [{i}/{len(targets)}] {row.get('title')} year_guess={er['sos_search'].get('likely_start_year_guess')}")
        except Exception as e:
            print(f"  [{i}] FAIL {row.get('title')}: {e}")
        time.sleep(0.6)
    OUT.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
