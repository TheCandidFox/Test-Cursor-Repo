#!/usr/bin/env python3
"""Second-pass enrichment: on-site 'since/established' claims + BBB fetch attempts."""

from __future__ import annotations

import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import quote

import requests

ROOT = Path(__file__).resolve().parents[1]
ROWS = json.loads((ROOT / "raw" / "audit_results.json").read_text())
OUT = ROOT / "raw" / "external_enrichment_pass2.json"
LISTINGS = ROOT / "listings"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"

SINCE_RE = re.compile(
    r"(?:since|established|est\.?|founded|serving.*?since|family.?owned.*?since)\s*(?:in\s*)?(19[8-9]\d|20[0-2]\d)",
    re.I,
)


def extract_since_from_site(url: str) -> dict:
    if not url:
        return {"since_years": [], "error": "no url"}
    try:
        r = requests.get(url, timeout=15, headers={"User-Agent": UA}, allow_redirects=True)
        text = r.text
        years = sorted({int(y) for y in SINCE_RE.findall(text)})
        # also plain "Serving Greater X since 2007"
        years += [int(y) for y in re.findall(r"since\s+(19[8-9]\d|20[0-2]\d)", text, re.I)]
        years = sorted(set(years))
        snippets = []
        for m in SINCE_RE.finditer(text):
            start = max(0, m.start() - 40)
            end = min(len(text), m.end() + 60)
            sn = re.sub(r"<[^>]+>", " ", text[start:end])
            sn = re.sub(r"\s+", " ", sn).strip()
            if sn:
                snippets.append(sn[:200])
        return {"since_years": years, "snippets": snippets[:5], "status": r.status_code}
    except Exception as e:
        return {"since_years": [], "error": str(e)[:200]}


def try_bbb(name: str, city: str, state: str = "NM") -> dict:
    # BBB search page
    q = quote(f"{name} {city} {state}")
    search_url = f"https://www.bbb.org/search?find_text={q}&find_type=Business&find_loc={quote(city + ', ' + state)}"
    out = {"search_url": search_url, "profile_url": None, "founding_date": None, "bbb_opened": None, "snippets": []}
    try:
        r = requests.get(search_url, timeout=15, headers={"User-Agent": UA})
        # find profile links
        links = re.findall(r'href="(/us/nm/[^"]+/profile/[^"]+)"', r.text)
        if not links:
            links = re.findall(r'href="(https://www\.bbb\.org/us/nm/[^"]+/profile/[^"]+)"', r.text)
        if links:
            path = links[0]
            profile = path if path.startswith("http") else "https://www.bbb.org" + path
            out["profile_url"] = profile
            pr = requests.get(profile, timeout=15, headers={"User-Agent": UA})
            # foundingDate in json-ld
            fd = re.search(r'"foundingDate"\s*:\s*"([^"]+)"', pr.text)
            if fd:
                out["founding_date"] = fd.group(1)
            bo = re.search(r"BBB File Opened:\s*</[^>]+>\s*([^<\n]+)", pr.text, re.I)
            if not bo:
                bo = re.search(r"File Opened[^0-9]*([0-9]{1,2}/[0-9]{1,2}/[0-9]{4})", pr.text, re.I)
            if bo:
                out["bbb_opened"] = bo.group(1).strip()
            # employees
            emp = re.search(r'"numberOfEmployees"[^}]*"value"\s*:\s*"(\d+)"', pr.text)
            if emp:
                out["employees"] = emp.group(1)
            out["status"] = pr.status_code
        else:
            out["status"] = r.status_code
            out["note"] = "no profile link in search HTML (may be blocked/JS)"
    except Exception as e:
        out["error"] = str(e)[:200]
    return out


def patch_markdown(file_name: str, block: str):
    path = LISTINGS / file_name
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    marker = "## Live enrichment pass 2"
    if marker in text:
        return
    path.write_text(text.rstrip() + "\n\n" + block + "\n", encoding="utf-8")


def main():
    # All with websites first, plus top formal entities
    targets = [r for r in ROWS if r.get("website")]
    print(f"Pass2 site-since extraction for {len(targets)} websites...")
    results = []

    def job(r):
        site = extract_since_from_site(r.get("website") or "")
        return r, site

    site_map = {}
    with ThreadPoolExecutor(max_workers=20) as ex:
        futs = [ex.submit(job, r) for r in targets]
        for i, fut in enumerate(as_completed(futs), 1):
            r, site = fut.result()
            site_map[r["placeId"]] = site
            if i % 40 == 0:
                print(f"  sites {i}/{len(targets)}")

    # BBB for top 40 formal / high review
    bbb_targets = sorted(
        ROWS,
        key=lambda r: (
            0 if re.search(r"LLC|Inc", r.get("title") or "", re.I) else 1,
            -(r.get("reviewsCount") or 0),
        ),
    )[:40]
    print(f"BBB attempts for {len(bbb_targets)}...")
    for i, r in enumerate(bbb_targets, 1):
        bbb = try_bbb(r.get("title") or "", r.get("city") or "Albuquerque", "NM")
        site = site_map.get(r["placeId"], {})
        rec = {
            "placeId": r["placeId"],
            "title": r.get("title"),
            "file": r.get("file"),
            "site_since": site,
            "bbb": bbb,
        }
        results.append(rec)
        years = site.get("since_years") or []
        lines = [
            "## Live enrichment pass 2 (site claims + BBB)",
            "",
            f"- **Years claimed on website (since/established):** {years or '—'}",
            f"- **BBB profile:** {bbb.get('profile_url') or 'not found / blocked'}",
            f"- **BBB foundingDate:** {bbb.get('founding_date') or '—'}",
            f"- **BBB file opened:** {bbb.get('bbb_opened') or '—'}",
            f"- **BBB employees (if listed):** {bbb.get('employees') or '—'}",
            "",
        ]
        if site.get("snippets"):
            lines.append("### Website longevity snippets")
            lines.append("")
            for s in site["snippets"][:3]:
                lines.append(f"> {s}")
                lines.append("")
        if r.get("file"):
            patch_markdown(r["file"], "\n".join(lines))
        print(f"  [{i}] {r.get('title')}: since={years} bbb={bbb.get('founding_date')}")
        time.sleep(0.5)

    # Also patch markdown for non-BBB targets that have since years
    bbb_ids = {r["placeId"] for r in bbb_targets}
    for r in targets:
        if r["placeId"] in bbb_ids:
            continue
        site = site_map.get(r["placeId"] or "", {})
        if not site.get("since_years"):
            continue
        lines = [
            "## Live enrichment pass 2 (site claims + BBB)",
            "",
            f"- **Years claimed on website (since/established):** {site.get('since_years')}",
            "",
        ]
        if site.get("snippets"):
            lines.append("### Website longevity snippets")
            lines.append("")
            for s in site["snippets"][:3]:
                lines.append(f"> {s}")
                lines.append("")
        if r.get("file"):
            patch_markdown(r["file"], "\n".join(lines))
        results.append({"placeId": r["placeId"], "title": r.get("title"), "file": r.get("file"), "site_since": site, "bbb": None})

    OUT.write_text(json.dumps({"bbb_batch": results, "all_site_since": {k: v for k, v in site_map.items() if v.get("since_years")}}, indent=2), encoding="utf-8")
    with_since = sum(1 for v in site_map.values() if v.get("since_years"))
    print(f"Sites with since/established claim: {with_since}")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
